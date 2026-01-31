# Experiments in English
#baseline
python3 run_experiment.py --prompt_path "prompts/eng/system - baseline 0.md" --model_name "google/gemma-3-4b-it"       --batch_size 64
python3 run_experiment.py --prompt_path "prompts/eng/system - baseline 1.md" --model_name "google/gemma-3-4b-it"       --batch_size 64
python3 run_experiment.py --prompt_path "prompts/eng/system - baseline 2.md" --model_name "google/gemma-3-4b-it"       --batch_size 64
python3 run_experiment.py --prompt_path "prompts/eng/system - baseline 2.md" --model_name "gemma3:12b-it-qat"
python3 run_experiment.py --prompt_path "prompts/eng/system - baseline 2.md" --model_name "gemma3:27b-it-qat"

# eurollm
python3 run_experiment.py --prompt_path "prompts/eng/system - baseline 2.md" --model_name "utter-project/EuroLLM-9B-Instruct" --batch_size 16

# static few shot
python3 run_experiment.py --prompt_path "prompts/eng/static few-shot k=2.md"   --model_name "gemma3:27b-it-qat"

# english RAG
python3 run_experiment.py --prompt_path "prompts/eng/rag.md"                 --model_name "gemma3:27b-it-qat" --dataset_path "datasets/RAG/hf_eng_k=1"

# dynamic few-shot
python3 run_experiment.py --prompt_path "prompts/eng/dynamic few-shot k=1.md" --model_name "gemma3:27b-it-qat" --dataset_path "datasets/dynamic_few_shot/hf_eng_k=1"

# NER
python3 run_experiment.py --prompt_path "prompts/eng/entity-aware.md" --model_name "gemma3:27b-it-qat" --dataset_path "datasets/hf_eng_annotations"

# CoT
python3 run_experiment.py --prompt_path "prompts/eng/CoT.md" --model_name "gemma3:27b-it-qat" --dataset_path "datasets/hf_eng" --max_new_tokens 1000


# Experiments in Serbian
# baseline
python3 run_experiment.py --prompt_path "prompts/ser/system - baseline 2.md"    --model_name "gemma3:27b-it-qat" --dataset_path "datasets/hf_ser"                           --language "ser"

# static few shot
python3 run_experiment.py --prompt_path "prompts/ser/static few-shot k=2.md"    --model_name "gemma3:27b-it-qat" --dataset_path "datasets/hf_ser"                           --language "ser"

# dynamic few shot
python3 run_experiment.py --prompt_path "prompts/ser/dynamic few-shot k=1.md"   --model_name "gemma3:27b-it-qat" --dataset_path "datasets/dynamic_few_shot/hf_ser_k=1"      --language "ser"

# serbian RAG
python3 run_experiment.py --prompt_path "prompts/ser/rag.md"                    --model_name "gemma3:27b-it-qat" --dataset_path "datasets/RAG/hf_ser_k=1"                   --language "ser"

# NER
python3 run_experiment.py --prompt_path "prompts/ser/entity-aware.md"   --model_name "gemma3:27b-it-qat" --dataset_path "datasets/hf_ser_annotations/"                      --language "ser"

# CoT
python3 run_experiment.py --prompt_path "prompts/ser/CoT.md"                    --model_name "gemma3:27b-it-qat" --dataset_path "datasets/hf_ser" --max_new_tokens 1000     --language "ser"
