import os; os.chdir('..') if 'init.py' not in os.listdir() else None
from init import init; init()
from IPython.display import Markdown
from common import *
from time import time


def run_experiment(config: LlmConfig):
    #  Load the model
    chat_model = get_chat_model(config)

    # Load the dataset
    from datasets import load_from_disk
    dataset = load_from_disk(config.dataset_path)

    # Add system message
    already_has_sys_msg = dataset['input'][0][0]['role'] == 'system'
    if not already_has_sys_msg:
        dataset = add_system_message(dataset, config)

    # Filter out first two call_ids for few-shot prompts
    if 'static few-shot' in config.prompt_name:
        unique_call_ids = sorted(list(set(dataset['call_id'])))
        first_two_call_ids = unique_call_ids[:2]
        dataset = dataset.filter(lambda example: example['call_id'] not in first_two_call_ids)

    # ## Generate responses
    start_time = time()
    pred_outputs = generate_responses(dataset, chat_model, config)
    dataset = dataset.add_column('pred_output', pred_outputs)
    generate_time = time() - start_time

    # ### Calculate Metrics
    # Once we have a dataset with ground truth texts (from nurses) and predicted texts (from llm) we can compute any metric (e.g., BLEU).
    extract_content = lambda messages: [msg['content'] for msg in messages]
    predictions = extract_content(dataset['pred_output'])
    references = extract_content(dataset['output'])

    results = compute_all_metrics(predictions=predictions, references=references, config=config)

    # save results
    dataset.save_to_disk(config.results_dataset_path)
    file_path = save_results_to_disk(config, generate_time=generate_time, **results)
    print(f'logged to {file_path}')


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()

    parser.add_argument('--language', type=str, default='eng', help='Language code')
    parser.add_argument('--prompt_path', type=str, default='prompts/eng/system - baseline 0.md', help='Path to the prompt file')
    parser.add_argument('--dataset_path', type=str, default='datasets/hf_eng', help='Path to the dataset')
    parser.add_argument('--model_name', type=str, default='gemma3:4b', help='Name of the model to use')
    parser.add_argument('--metrics', nargs='+', default=['bleu', 'rouge', 'bertscore'], help='List of metrics to use')

    parser.add_argument('--batch_size', type=int, default=96, help='Batch size to use')
    parser.add_argument('--attn_implementation', type=str, default='eager', help='Attention implementation type')
    parser.add_argument('--max_new_tokens', type=int, default='100', help='Max num of new tokens')


    args = parser.parse_args()

    # Load config
    config = LlmConfig(
        model_name=args.model_name,
        language=args.language,
        prompt_path=args.prompt_path,
        dataset_path=args.dataset_path,
        metrics=args.metrics,
        kwargs=dict(
            batch_size=args.batch_size,
            attn_implementation=args.attn_implementation
        ),
        max_new_tokens=args.max_new_tokens
    )
    
    run_experiment(config)

    if config.model_config == ChatOllama:
        # stop ollama to not overflow gpu
        import subprocess
        ollama_ = os.path.expanduser('~/ollama/bin/ollama') if os.environ['REMOTE_SERVER'] else 'ollama'
        subprocess.run([ollama_, 'stop', config.model_name])