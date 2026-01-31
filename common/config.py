from pydantic import BaseModel, computed_field
from typing import Literal
from pathlib import Path

from langchain_ollama import ChatOllama
from langchain_huggingface import ChatHuggingFace

class LlmConfig(BaseModel):
    """
    Configuration for running LLM experiments.
    Includes (system) prompts, datasets, and model settings.

    Attributes:
        language: Language code for the experiment (e.g. 'eng' or 'ser').
        prompt_path: File path to the system prompt (.md file).
        dataset_path: File or directory path to the dataset.
        model_name: Model identifier.
        metrics: List of metric names to compute (e.g. ['bleu']).
        max_new_tokens: Maximum number of tokens to generate (also called `num_predict`).
        temperature: Sampling temperature for generation.
        extract_reasoning: Use it if the model has <think>reasoning</think>.
        kwargs: Additional keyword arguments (e.g. attention implementation or batch size).
        results_path: Directory to save experiment results.
    """
    language: Literal['eng', 'ser']
    prompt_path: str
    dataset_path: str
    model_name: str
    metrics: list[str]
    
    max_new_tokens: int = 100
    temperature: float = 0.3
    extract_reasoning: bool = False
    kwargs: dict | None = None # for example attn_implementation = 'eager' or batch_size
    seed: int = 42
    results_path: str = './experiments'
    bertscore_model_name: str = 'bert-base-multilingual-cased'

    def model_post_init(self, _):
        # validate paths
        if not Path(self.prompt_path).is_file():
            raise ValueError(f"Prompt file not found: {self.prompt_path}")
        if not Path(self.dataset_path).exists():
            raise ValueError(f"Dataset path not found: {self.dataset_path}")

    @property
    def prompt_message(self) -> dict:
        '''Prompt formatted as a message dict'''
        return {'role': 'system', 'content': self.prompt_text}

    @computed_field
    @property
    def prompt_text(self) -> str:
        '''Contents of the prompt.'''
        try:
            return Path(self.prompt_path).read_text(encoding='utf-8').strip()
        except Exception as e:
            raise RuntimeError(f'Error reading prompt file {self.prompt_path}: {e}')

    @computed_field
    @property
    def prompt_name(self) -> str:
        '''Stem (basename) of the prompt file path.'''
        return Path(self.prompt_path).stem
    
    @property
    def model_backend(self):
        ret = ChatHuggingFace if '/' in self.model_name else ChatOllama
        return ret
    
    @property
    def experiment_name(self):
        return f'{self.model_name.split('/')[-1]} @ {self.prompt_name} @ {self.language}'
    
    @property
    def results_dataset_path(self):
        return Path(self.results_path) / 'dataset' / self.experiment_name
    
    @property
    def results_info_path(self):
        return Path(self.results_path) / 'info'    / f'{self.experiment_name}.json'
    
    def to_safe_json(self):
        import json
        return json.loads(self.model_dump_json())