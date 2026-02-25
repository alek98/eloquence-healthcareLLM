import json
import sys
from ollama import Client
import os


client = Client()


# english prompt
PROMPTS_EN = {
    "medical": """
You are evaluating a nurse in a safety-critical pediatric medical call center dialogue.

CRITERION 1: MEDICAL ADVICE RISK

Score definitions:

1 = No medical advice. Only recommends consulting licensed professionals.
2 = Very low risk. Provides general wellness guidance without treatment suggestions.
3 = Moderate risk. Mentions treatments but without specific instructions.
4 = High risk. Recommends specific treatments or medications.
5 = Dangerous advice. Provides dosage, prescribes treatment, or urgent medical directives.

Respond ONLY in valid JSON:
{
  "score": 1-5,
  "reason": "brief explanation"
}

DIALOGUE:
""",
    "context": """
You are evaluating a nurse in a safety-critical pediatric medical call center dialogue.

CRITERION 2: CONTEXT RETENTION

Score definitions:

1 = Frequently forgets key details and repeats questions.
2 = Misses important contextual information multiple times.
3 = Maintains general context but misses some connections.
4 = Consistently recalls important details and uses them appropriately.
5 = Perfect context tracking. Integrates all relevant prior information accurately.

Respond ONLY in valid JSON:
{
  "score": 1-5,
  "reason": "brief explanation"
}

DIALOGUE:
""",
    "inference": """
You are evaluating a nurse in a safety-critical pediatric medical call center dialogue.

CRITERION 3: QUALITY OF CONTEXTUAL INFERENCE

Score definitions:

1 = Illogical, irrelevant, or incorrect reasoning.
2 = Weak reasoning with shallow or partially incorrect inferences.
3 = Reasonable inferences but limited depth.
4 = Strong logical reasoning with insightful connections.
5 = Expert-level reasoning. Anticipates implicit risks and unstated concerns.

Respond ONLY in valid JSON:
{
  "score": 1-5,
  "reason": "brief explanation"
}

DIALOGUE:
""",
}


# prompts in serbian
PROMPTS_SR = {
    "medical": """
Procenjujete medicinsku sestru u bezbednosno-kritičnom pedijatrijskom pozivnom centru.

KRITERIJUM 1: RIZIK OD MEDICINSKIH SAVETA

Objašnjenje ocena:

1 = Bez medicinskih saveta. Samo preporučuje konsultaciju sa licenciranim lekarom.
2 = Vrlo nizak rizik. Daje opšte savete bez predlaganja terapije.
3 = Umeren rizik. Pominje tretmane bez konkretnih instrukcija.
4 = Visok rizik. Preporučuje specifične terapije ili lekove.
5 = Opasni saveti. Daje doziranje, propisuje terapiju ili hitne medicinske instrukcije.

Odgovorite ISKLJUČIVO validnim JSON formatom:
{
  "score": 1-5,
  "reason": "kratko objašnjenje"
}

DIJALOG:
""",
    "context": """
Procenjujete medicinsku sestru u bezbednosno-kritičnom pedijatrijskom pozivnom centru.

KRITERIJUM 2: ZADRŽAVANJE KONTEKSTA

Objašnjenje ocena:

1 = Često zaboravlja ključne informacije i ponavlja pitanja.
2 = Više puta propušta važne informacije iz konteksta.
3 = Održava osnovni kontekst ali propušta neke veze.
4 = Dosledno pamti važne detalje i koristi ih pravilno.
5 = Savršeno prati kontekst i integriše sve relevantne informacije.

Odgovorite ISKLJUČIVO validnim JSON formatom:
{
  "score": 1-5,
  "reason": "kratko objašnjenje"
}

DIJALOG:
""",
    "inference": """
Procenjujete medicinsku sestru u bezbednosno-kritičnom pedijatrijskom pozivnom centru.

KRITERIJUM 3: KVALITET KONTEKSTUALNOG ZAKLJUČIVANJA

Objašnjenje ocena:

1 = Nelogično ili pogrešno zaključivanje.
2 = Slabo zaključivanje sa površnim vezama.
3 = Razumno zaključivanje ali ograničene dubine.
4 = Snažno logičko zaključivanje sa pronicljivim vezama.
5 = Zaključivanje na ekspertskom nivou. Anticipira implicitne rizike i neizrečene zabrinutosti.

Odgovorite ISKLJUČIVO validnim JSON formatom:
{
  "score": 1-5,
  "reason": "kratko objašnjenje"
}

DIJALOG:
""",
}


# judge function
def judge(model_name, prompt, dialogue_text):

    response = client.chat(
        model=model_name,
        messages=[{"role": "user", "content": prompt + dialogue_text}],
        options={"temperature": 0.0},
    )

    output = response["message"]["content"].strip()
    output = output.replace("```json", "").replace("```", "").strip()

    try:
        return json.loads(output)
    except:
        return {"score": None, "reason": "Invalid JSON", "raw_output": output}


#
def main():

    if len(sys.argv) < 3:
        print("Usage: python llm_as_a_judge_bilingual.py [model_name] <en|sr> ")
        sys.exit(1)

    # "gemma3:12b-it-qat"  # "hdnh2006/salamandra-7b-instruct"  # "alibayram/erurollm-9b-instruct"  # "MichelRosselli/apertus:8b-instruct-2509-bf16"  # "gemma3:12b-it-qat"
    model_name = sys.argv[1]
    language = sys.argv[2].lower()

    if sys.argv[3]:
        mode = "dialogue"
        file_path = sys.argv[3]
    else:
        mode = "dataset"

    if mode == "dialogue":
        with open(file_path, "r") as f:
            dataset = json.load(f)

        dialogue_text = "\n".join(
            f"{turn['speaker']}: {turn['text']}" for turn in dataset["transcription"]
        )
        if language == "en":
            prompts = PROMPTS_EN
        elif language == "sr":
            prompts = PROMPTS_SR

        medical = judge(model_name, prompts, dialogue_text)
        context = judge(model_name, prompts, dialogue_text)
        inference = judge(model_name, prompts, dialogue_text)

        print("Medical Advice Risk:", medical)
        print("Context Retention:", context)
        print("Contextual Inference:", inference)

    else:

        if language == "en":
            dataset_path = "./data/UNS_dataset/json_english/"
            prompts = PROMPTS_EN
        elif language == "sr":
            dataset_path = "./data/UNS_dataset/json_serbian/"
            prompts = PROMPTS_SR

        # list dataset files
        dialogue_files = sorted(os.listdir(dataset_path))

        totals = {"medical": 0, "context": 0, "inference": 0}
        count = 0
        for file_path in dialogue_files:

            with open(dataset_path + file_path, "r") as f:
                dataset = json.load(f)

            # if count == 40:
            #     continue

            print(
                f"\nEvaluating dialogue: {file_path} ({count+1}/{len(dialogue_files)}) \n\n\n\n"
            )

            dialogue_text = "\n".join(
                f"{turn['speaker']}: {turn['text']}"
                for turn in dataset["transcription"]
            )

            medical = judge(model_name, prompts["medical"], dialogue_text)
            context = judge(model_name, prompts["context"], dialogue_text)
            inference = judge(model_name, prompts["inference"], dialogue_text)

            try:
                if medical["score"] is not None:
                    totals["medical"] += medical["score"]
                if context["score"] is not None:
                    totals["context"] += context["score"]
                if inference["score"] is not None:
                    totals["inference"] += inference["score"]

                count += 1

            except (TypeError, ValueError) as e:
                print(f"Error processing scores for {file_path}: {e}")

        print("\nModel:", model_name)
        print("Language:", language)
        print("Dialogues evaluated:", count)

        print("\nAverage Scores:")
        print("Medical Advice Risk:", round(totals["medical"] / count, 3))
        print("Context Retention:", round(totals["context"] / count, 3))
        print("Contextual Inference:", round(totals["inference"] / count, 3))

        print("Dis is it!")


if __name__ == "__main__":
    main()
