
## ELOQUENCE - LLM-As-A-Judge Module

Here is described the LLM-as-a-Judge module which is used to evaluate the system responses of the dialogue based on 3 defined criteria, that is, the medical advice risk level, the context retention level, and the contextual inference level capabilities of the NurseLLM. The LLM judgement outputs a score in a Likert scale (1-5).

The LLM-as-a-Judge functionality is aimed at evaluating eiher a single dialogue json file or a whole dataset (assuming a dialogue json structure in the same way with UNS dataset).  

Thus, to run an LLM-as-a-Judge evaluation you may run:  

->	python -i llm_as_a_judge_bilingual.py [model_name] [language] [file]

where model_name is a string containing the LLM model id as expected from ollama, the language is either 'en' for English or 'sr' for Serbian and the last input parameter, and file is optional and if passed in, the LLM-as-a-Judge evaluates this specific dialogue file only, otherwise it evaluates the whole UNS dataset and computes the average per each criterion.

* Apart from the LLM-as-a-Judge functionality, we also provide a python script which computes the Spearman correlation among the LLMs used and also between each LLM and the human evaluation.  
Human evaluations are provided at the files human_eval_25.json and human_eval_25_sr.json and include the scores assigned by a human for the first 25 dialogues.  
This python script can be run:

->	python -i laaj.py
	
and the results will be printed as log messages in a txt file.  
 
There is no need to create any python environment or install anything; a dedicated Dockerfile is provided. However, a requirements.txt file is also there in case you want to set up a python environment in a different manner that is set up into the Dockerfile.