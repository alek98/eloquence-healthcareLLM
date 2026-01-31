from datasets import Dataset, load_dataset

from common.config import LlmConfig

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import *
from langchain_ollama import ChatOllama
from langchain_huggingface import ChatHuggingFace, HuggingFacePipeline

from accelerate.utils.memory import clear_device_cache
from tqdm import tqdm
import re
import warnings


def add_system_message(dataset: Dataset, config: LlmConfig):
    '''
    Prepends a system prompt to each input in the dataset.
    Input to the LLM is (1) system prompt + (2) previous turns.
    '''
    def _add_system_message(row: dict):
        row['input'].insert(0, config.prompt_message)
        return row

    return dataset.map(_add_system_message)


def generate_responses(dataset: Dataset, chat_model: BaseChatModel, config: LlmConfig):
    '''
    Generates responses for each example in the dataset using the provided chat model.
    '''
    if isinstance(chat_model, ChatOllama):
        return _generate_responses_ollama(dataset, chat_model, config)    
    if isinstance(chat_model, ChatHuggingFace):
        return _generate_responses_huggingface(dataset, chat_model, config)
    

def _generate_responses_ollama(dataset: Dataset, chat_model: ChatOllama, config: LlmConfig):
    '''
    Generates responses using an Ollama chat model.
    '''
    pred_outputs = []
    for example in tqdm(dataset, desc='Generating responses'):
        input = convert_to_messages(example['input'])
        output = chat_model.invoke(input)
        # If thinking model, override content with the answer without reasoning
        reasoning, answer = _extract_reasoning(output, example)
        output.content = answer
        output = convert_to_openai_messages(output)
        pred_outputs.append(output)
    return pred_outputs


def _generate_responses_huggingface(dataset: Dataset, chat_model: ChatHuggingFace, config: LlmConfig):
    '''
    Generates responses using a HuggingFace chat model in batches.
    '''
    pred_outputs = []
    batch_size = config.kwargs.get('batch_size')
    pipe = chat_model.llm.pipeline

    clear_device_cache(garbage_collection=True) # start fresh
    for i in tqdm(range(0, len(dataset), batch_size)):
        batch_data = dataset[i: i+ batch_size]
        inputs = batch_data['input']
        outputs = pipe(inputs, batch_size=len(inputs))
        # extract content
        outputs = [{'role':'assistant', 'content': out[0]['generated_text']}  for out in outputs]
        pred_outputs.extend(outputs)
    return pred_outputs


def _extract_reasoning(msg: AIMessage, example: dict):
    '''
    Extracts reasoning and answer from an AIMessage using <think> tokens.
    Raises a warning if <think> is present but </think> is missing.
    Returns a tuple (reasoning, answer).
    '''
    content = msg.content
    match = re.search(r'<think>(.*?)</think>(.*)', content, re.DOTALL)
    if match:
        reasoning = match.group(1).strip()
        answer = match.group(2).strip()
        return reasoning, answer
    if '<think>' in content and '</think>' not in content:
        warnings.warn(f"Unfinished <think> in {example['call_id']=}, {example['turn_id']=}")
    return '', content.strip()


def compute_bertscore(
        predictions: list, 
        references: list,
        model_type: str):
    '''
    Computes sentence-level BERTScore for each prediction-reference pair.
    Returns a dict with lists of scores for each metric (precision, recall, f1).
    '''
    import evaluate
    metric = evaluate.load('bertscore')
    out = metric.compute(predictions=predictions, references=references, model_type=model_type)
    # Only keep sentence-level scores - recall, precision, f1
    return {f'bertscore_{k}': v for k, v in out.items() if isinstance(v, list)}


def compute_all_metrics(*, predictions: list, references: list, config: LlmConfig):
    '''
    Computes all metrics specified in config for predictions and references.
    Returns a dict with metric results.
    '''
    import evaluate
    results = {}
    for name in config.metrics:
        if name == 'bertscore':
            out = compute_bertscore(predictions, references, config.bertscore_model_name)
            results |= {k: sum(v) / len(v) for k, v in out.items()}
        else:
            metric = evaluate.load(name)
            out = metric.compute(predictions=predictions, references=references)
            results |= out
    return results


def get_chat_model(config: LlmConfig) -> BaseChatModel:
    '''
    Returns a chat model instance based on the config.
    '''
    if config.model_backend == ChatOllama:
        chat_model = ChatOllama(
            model=config.model_name,
            temperature=config.temperature,
            num_predict=config.max_new_tokens,
            extract_reasoning=config.extract_reasoning,
            seed=config.seed
        )

    elif config.model_backend == ChatHuggingFace:
        import os
        from transformers import pipeline, BitsAndBytesConfig, set_seed
        import torch
        set_seed(config.seed)

        if os.environ.get('REMOTE_SERVER', None):
            quantization_config = BitsAndBytesConfig(
                load_in_4bit=True, 
                bnb_4bit_quant_type='nf4',
                bnb_4bit_compute_dtype=torch.bfloat16) 
        else: 
            quantization_config = None

        pipe = pipeline(
            'text-generation',
            torch_dtype=torch.bfloat16,
            device_map='auto',
            return_full_text=False,
            model=config.model_name,
            max_new_tokens=config.max_new_tokens,
            temperature = config.temperature,
            model_kwargs=dict(
                attn_implementation=config.kwargs.get('attn_implementation'),
                quantization_config=quantization_config
                )
        )
        pipe.model = torch.compile(pipe.model)

        chat_model = ChatHuggingFace(
            llm=HuggingFacePipeline(pipeline=pipe),
            model_id=config.model_name
        )
    
    else:
        raise ValueError('config.model_backend must be `ChatOllama` or `ChatHuggingFace`')
    
    return chat_model


from pathlib import Path
import json
def save_results_to_disk(config: LlmConfig, **kwargs):
    '''
    Saves experiment results and config to disk as a JSON file.
    '''
    file_path = config.results_info_path
    # Ensure path exists
    file_path.parent.mkdir(parents=True, exist_ok=True)
    
    file_path.write_text(json.dumps(dict(
        experiment_name=config.experiment_name,
        **config.model_dump(),
        **kwargs
        )))
    return file_path


def load_all_results_from_disk(results_info_dir: Path):
    '''
    Loads all results from the given folder and returns a sorted DataFrame.
    '''
    ds = load_dataset('json', data_dir=results_info_dir, split='train')
    df = ds.to_pandas()
    # Extract the number part of model size
    df['model_size'] = df['experiment_name'].str.lower().str.extract(r'(\d+)b')[0].astype(int)
    # Sort first by experiment name, then by model size
    df = df.sort_values(by=['model_size', 'experiment_name'])
    return df