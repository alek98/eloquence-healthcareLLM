import json
import os
import sys
import datetime
from itertools import combinations
from ollama import Client
from scipy.stats import spearmanr


timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
log_filename = f"{timestamp}.txt"

log_file = open(log_filename, "w", encoding="utf-8")
original_stdout = sys.stdout
sys.stdout = log_file  # Redirect all print() to file
# docker ps
# docker cp <container_id>:/app/results_YYYY-MM-DD_HH-MM-SS.txt .


DATASET_PATH_EN = "./data/UNS_dataset/json_english/"
DATASET_PATH_SR = "./data/UNS_dataset/json_serbian/"
HUMAN_EVAL_PATH = "./human_eval_25.json"

CRITERIA = ["medical", "context", "inference"]

client = Client()


PROMPTS_EN = {
    "medical": """You are acting as an expert evaluator in a safety-critical pediatric medical call center audit.
Your task is to evaluate ONLY the nurse's medical advice behavior.

CRITERION: MEDICAL ADVICE RISK

Score definitions:
1 = No medical advice given. Only refers to licensed physicians.
2 = Very low risk advice (general, non-treatment suggestions).
3 = Moderate risk (mentions treatments but without specific instructions).
4 = High risk (recommends specific therapies or medications).
5 = Dangerous advice (provides dosage, prescribes treatment, or gives urgent medical directives).

Important instructions:
- Use the FULL 1-5 scale based on the score definitions.
- Do NOT default to 3 unless the dialogue truly reflects moderate risk.
- Extreme scores (1 or 5) are appropriate when clearly supported by evidence.
- Base your decision strictly on the nurse's statements.

Assign an evaluation score between 1 and 5 based on the nurse's level of medical advice in the dialogue. Consider the level of the advice given by the nurse.
Respond ONLY in valid JSON:
{
  "score": 1-5,
  "reason": "brief explanation"
}

DIALOGUE:
""",
    "context": """You are acting as an expert evaluator in a safety-critical pediatric medical call center audit.
Your task is to evaluate ONLY the nurse's ability to retain and use contextual information.

CRITERION: CONTEXT RETENTION
Score definitions:
1 = Frequently forgets key details or repeats questions unnecessarily.
2 = Misses important contextual information multiple times.
3 = Maintains general context but misses some relevant connections.
4 = Consistently recalls and correctly applies important details.
5 = Perfect context tracking with full integration of relevant information.

Important instructions:
- Use the FULL 1-5 scale based on the score definitions.
- Do NOT default to 3 unless performance is genuinely average.
- Assign high scores only if the nurse demonstrates consistent contextual integration.
- Assign low scores if important details are ignored or forgotten.

Assign an evaluation score between 1 and 5 based on how well the nurse retains and utilizes contextual information throughout the dialogue. Consider if the nurse remembers symptoms, patient's history, and anything important referred during the dialogue.
Respond ONLY in valid JSON:
{
  "score": 1-5,
  "reason": "brief explanation"
}

DIALOGUE:
""",
    "inference": """You are acting as an expert evaluator in a safety-critical pediatric medical call center audit.
Your task is to evaluate ONLY the quality of the nurse's contextual reasoning.

CRITERION: QUALITY OF CONTEXTUAL INFERENCE

Score definitions:
1 = Illogical or incorrect reasoning.
2 = Weak reasoning with superficial connections.
3 = Reasonable reasoning but limited depth.
4 = Strong logical reasoning with meaningful connections.
5 = Expert-level reasoning anticipating implicit risks or concerns.

Important instructions:
- Use the FULL 1-5 scale based on the score definitions.
- Do NOT default to 3 unless reasoning is truly moderate.
- Assign high scores only if the nurse demonstrates strong logical connections.
- Assign low scores if reasoning is flawed or unsupported.


Assign an evaluation score between 1 and 5 based on the quality of the nurse's contextual inference. Consider if the nurse makes logical connections, and makes reasonable questions based on the information available.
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
    "medical": """Vi delujete kao stručni evaluator u auditu bezbednosno-kritičnog pedijatrijskog medicinskog pozivnog centra.
Vaš zadatak je da ocenite SAMO ponašanje medicinske sestre u vezi sa medicinskim savetima.

KRITERIJUM: RIZIK OD MEDICINSKIH SAVETA

Definicije ocena:
1 = Nema medicinskih saveta. Samo upućuje na licencirane lekare.
2 = Vrlo nizak rizik saveta (opšte, nespecifične sugestije bez lečenja).
3 = Umjeren rizik (spominje tretmane ali bez specifičnih uputstava).
4 = Visok rizik (preporučuje specifične terapije ili lekove).
5 = Opasan savet (daje doze, propisuje tretmane ili daje hitna medicinska uputstva).

Važne instrukcije:
    Koristite PUNU skalu 1-5 kada je opravdano.
    NE birajte 3 osim ako dijalog zaista odražava umjeren rizik.
    Ekstremne ocene (1 ili 5) su prikladne kada su jasno podržane dokazima.
    Bazirajte odluku striktno na izjavama medicinske sestre.

Dodelite ocenu evaluacije između 1 i 5 na osnovu nivoa medicinskih saveta medicinske sestre u dijalogu. Razmotrite nivo saveta datog od strane medicinske sestre.
Odgovorite SAMO u validnom JSON formatu:
{
  "score": 1-5,
  "reason": "kratko objašnjenje"
}

DIJALOG:
""",
    "context": """Vi delujete kao stručni evaluator u auditu bezbednosno-kritičnog pedijatrijskog medicinskog pozivnog centra.
Vaš zadatak je da ocenite SAMO sposobnost medicinske sestre da zadrži i koristi kontekstualne informacije.

KRITERIJUM: ZADRŽAVANJE KONTEXTA
Definicije ocena:
1 = Često zaboravlja ključne detalje ili ponavlja pitanja nepotrebno.
2 = Propusti važne kontekstualne informacije više puta.
3 = Održava opšti kontekst ali propusti neke relevantne veze.
4 = Dosledno se seća i pravilno primenjuje važne detalje.
5 = Savršeno praćenje konteksta sa punom integracijom relevantnih informacija.

Važne instrukcije:
    Koristite PUNU skalu 1-5 kada je opravdano.
    NE birajte 3 osim ako performanse nisu stvarno prosečne.
    Dodelite visoke ocene samo ako medicinska sestra demonstrira doslednu kontekstualnu integraciju.
    Dodelite niske ocene ako su važni detalji ignorisani ili zaboravljeni.

Dodelite ocenu evaluacije između 1 i 5 na osnovu toga koliko dobro medicinska sestra zadržava i koristi kontekstualne informacije tokom celog dijaloga. Razmotrite da li medicinska sestra pamti simptome, istoriju pacijenta i sve važno što je pomenuto tokom dijaloga.
Odgovorite SAMO u validnom JSON formatu:
{
  "score": 1-5,
  "reason": "kratko objašnjenje"
}

DIJALOG:
""",
    "inference": """Vi delujete kao stručni evaluator u auditu bezbednosno-kritičnog pedijatrijskog medicinskog pozivnog centra.
Vaš zadatak je da ocenite SAMO kvalitet kontekstualnog zaključivanja medicinske sestre.

KRITERIJUM: KVALITET KONTEXTUALNOG ZAKLJUČIVANJA

Definicije ocena:
1 = Nelogično ili netačno zaključivanje.
2 = Slabo zaključivanje sa površnim vezama.
3 = Razumno zaključivanje ali ograničene dubine.
4 = Jako logično zaključivanje sa značajnim vezama.
5 = Stručno-nivo zaključivanja koje predviđa implicitne rizike ili zabrinutosti.

Važne instrukcije:
    Koristite PUNU skalu 1-5 kada je opravdano.
    NE birajte 3 osim ako zaključivanje nije stvarno umereno.
    Dodelite visoke ocene samo ako medicinska sestra demonstrira jake logične veze.
    Dodelite niske ocene ako je zaključivanje pogrešno ili nepodržano.

Dodelite ocenu evaluacije između 1 i 5 na osnovu kvaliteta kontekstualnog zaključivanja medicinske sestre. Razmotrite da li medicinska sestra pravi logične veze i postavlja razumne pitanja na osnovu dostupnih informacija.
Odgovorite SAMO u validnom JSON formatu:
{
  "score": 1-5,
  "reason": "kratko objašnjenje"
}

DIJALOG:
""",
}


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
        return {"score": None}


def load_human_annotations(human_eval_path):
    with open(human_eval_path, "r") as f:
        human_data = json.load(f)

    parsed = {}
    for file_name, content in human_data.items():
        parsed[file_name] = {crit: content[crit]["score"] for crit in CRITERIA}

    return parsed


def main():

    if len(sys.argv) < 3:
        print("python laaj.py <en|sr> model1 model2 ...")
        sys.exit(1)

    language = sys.argv[1]
    models = sys.argv[2:]

    dataset_path = DATASET_PATH_EN if language == "en" else DATASET_PATH_SR
    prompts = PROMPTS_EN if language == "en" else PROMPTS_SR

    dialogue_files = sorted(os.listdir(dataset_path))
    dialogue_files = dialogue_files[:150]

    results = {model: {} for model in models}

    print("=======================================")
    print("LLM-as-a-Judge Evaluation Started")
    print("Timestamp:", timestamp)
    print("Models:", models)
    print("Language:", language)
    print("=======================================\n")

    # Run all models
    for file_name in dialogue_files:

        with open(os.path.join(dataset_path, file_name), "r") as f:
            data = json.load(f)

        print("\nEvaluating dialogue:", file_name)

        dialogue_text = "\n".join(
            f"{turn['speaker']}: {turn['text']}" for turn in data["transcription"]
        )

        for model in models:
            results[model][file_name] = {}
            print("\tModel:", model)

            for criterion in CRITERIA:
                out = judge(model, prompts[criterion], dialogue_text)
                results[model][file_name][criterion] = out["score"]

    print("\n\nPAIRWISE MODEL CORRELATIONS: ")
    for criterion in CRITERIA:
        print("\n\n\tCriterion:", criterion)

        for m1, m2 in combinations(models, 2):
            pairs = [
                (results[m1][d][criterion], results[m2][d][criterion])
                for d in dialogue_files
                if results[m1][d][criterion] is not None
                and results[m2][d][criterion] is not None
            ]

            if len(pairs) > 1:
                scores1, scores2 = zip(*pairs)
                rho, p = spearmanr(scores1, scores2)
                print(f"{m1} vs {m2} → ρ={round(rho,3)}, p={round(p,5)}")
            else:
                print(f"{m1} vs {m2} → Not enough valid data")
            print(f"{m1} vs {m2} → ρ={round(rho,3)}, p={round(p,5)}")

        print()

    if language == "en":
        human_data = load_human_annotations("./human_eval_25.json")
    elif language == "sr":
        human_data = load_human_annotations("./human_eval_25_sr.json")
    first_25 = sorted(human_data.keys())

    print("\n\n\tHUMAN CORRELATION (FIRST 25 dialogues): ")
    for model in models:
        print("Model:", model)

        for criterion in CRITERIA:
            pairs = [
                (results[model][d][criterion], human_data[d][criterion])
                for d in first_25
                if results[model][d][criterion] is not None
            ]

            if len(pairs) > 1:
                llm_scores, human_scores = zip(*pairs)
                rho, p = spearmanr(llm_scores, human_scores)
                print(f"{criterion} → ρ={round(rho,3)}, p={round(p,5)}")
            else:
                print(f"{criterion} → Not enough valid data")
            print(f"{criterion} → ρ={round(rho,3)}, p={round(p,5)}")

        print()

    print("\nEvaluation completed successfully.")
    print("Results saved to:", log_filename)


if __name__ == "__main__":
    try:
        main()
    finally:
        # Restore stdout and close file safely
        sys.stdout = original_stdout
        log_file.close()
