# Eloquence Healthcare LLM

This project implements a **context-aware LLM assistant for medical call centers**.
It assists medical staff during conversations with parents reporting health concerns about their newborns.

The system gathers relevant, structured information during the call so that, when a doctor becomes available, they can seamlessly take over the conversation. By focusing on information collection rather than diagnosis, the system aims to reduce waiting times and speed up triage in high-volume call center settings.

## Motivation

Medical call centers often experience long wait times during peak hours. This project explores how LLMs can support **information gathering**, enabling doctors to focus on decision-making rather than initial data collection.

## Example Workflow

1. A parent describes symptoms during a call
2. The LLM guides the conversation with structured follow-up questions
3. Relevant context is captured and summarized
4. A doctor takes over the call with full situational awareness

## Project Structure

* `run_experiment.py` — Main script for running model experiments with different configurations
* `common/` — Shared utilities, configuration, dataset preparation, and core logic
* `prompts/` — Prompt templates for English and Serbian experiments
* `notebooks/` — Jupyter notebooks for data preparation, interactive evaluation, and results analysis
* `run_experiments.sh` — Bash script to reproduce the experiments and results mentioned in the study
* `init.py` — Project-wide initialization and bootstrapping

## Datasets

All experiments were conducted on a new corpus of 150 high-quality, real-world, multi-turn medical dialogues focusing on infant health topics. Available in both Serbian and English, it is specifically designed for evaluating context-aware, multi-turn medical dialogue systems.

Note: Both the English and Serbian versions are internal to the project and are not included in this repository. While they may be made public in the future, no specific information regarding their availability can be provided at this time.

## Quickstart

### 1) Create an environment and install dependencies

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2) Run an experiment

```bash
python run_experiment.py
```

## Configuration

To modify datasets, prompts, languages, retrieval settings (RAG), or other experiment parameters, start from:

```text
common/config.py
```
This file acts as the central configuration point for most experiments.

## Findings

![Comparison of prompting strategies](assets/results.png)

*Dynamic few-shot prompting* achieved the highest scores across the evaluated metrics. This approach uses  a non-fixed set of examples provided to the LLM that are dynamically selected based on the current state of the dialogue. The examples are chosen using semantic similarity search to closely match the caller's current concerns and language.
Overall, the results suggest that prompt design has a measurable impact on performance, and that semantic similarity metrics are well-suited for this task.
Differences in performance were observed across prompting strategies.

## Disclaimer

⚠️ **Important**
This project is intended for **research and experimental purposes**.
It does **not** provide medical advice and must not be used for diagnosis, treatment, or clinical decision-making in real-world settings.