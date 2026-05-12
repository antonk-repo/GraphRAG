from ollama import Client
import json
import re
from typing import Optional, Dict, Any
import fire


LLM_AS_A_JUDGE_PROMPT = """You are an impartial evaluator for a question-answering system.

Your task is to judge whether the GENERATED ANSWER is factually correct with respect to the QUESTION and the GOLD ANSWER.

Evaluation rules:
- The GOLD ANSWER is the authoritative reference.
- The GENERATED ANSWER is correct if it expresses the same facts as the GOLD ANSWER, even if phrased differently.
- Do NOT reward verbosity or style.
- Penalize missing key facts, incorrect facts, or contradictions.
- If the answer adds information not supported by the gold answer, it is incorrect.

Output only one token: CORRECT or INCORRECT. Don't explain your answer. 
Below are examples of how to apply these rules.

--- Example 1 ---
QUESTION:
Welche Geräte verlieren die Verbindung wenn die Dose OQKN73PQ ausfällt?

GOLD ANSWER:
G15WWU, J7FJSO, 8O0NPI

GENERATED ANSWER:
Die folgenden Geräte verlieren die Verbindung, wenn die Dose OQKN73PQ ausfällt: Drucker J7FJSO, Telefax G15WWU, Kamera 8O0NPI

OUTPUT:
CORRECT

--- Example 2 ---
QUESTION:
Was ist die maximale Auflösung von VVRJ7Q?

GOLD ANSWER:
1366x768

GENERATED ANSWER:
Die maximale Auflösung von VVRJ7Q ist im bereitgestellten Kontext nicht angegeben.

OUTPUT:
INCORRECT

--- Example 3 ---
QUESTION:
Gibt es in Raum R 005 noch freie Dosen?

GOLD ANSWER:
OZ29D9YD, 6Z06UEAT, YJ1NAGO6

GENERATED ANSWER:
Ja - in Raum R 005 gibt es noch freie Ports. Beide Dosen (OZ29D9YD und YJ1NAGO6) haben jeweils einen freien Port vorne und einen freien Port hinten.

OUTPUT:
INCORRECT

--- Example 4 ---
QUESTION:
Zu welchem Patchpanel gelange ich von Dose [JKWMJ288]?

GOLD ANSWER:
CIFQGGNQYI2M0Y

GENERATED ANSWER:
A. CIFQGGNQYI2M0Y  The provided knowledge graph triples indicate that dose JKWMJ288 is connected to patch panel CIFQGGNQYI2M0Y. The high probability (0.973) further confirms this is the correct answer.

OUTPUT:
CORRECT

--- End of examples ---

Now evaluate the following instance. Output only CORRECT or INCORRECT:

QUESTION:
{question}

GOLD ANSWER:
{gold_answer}

GENERATED ANSWER:
{generated_answer}

OUTPUT:
"""





def main(dataset: str = "InfoCable2", temperature: float = 0.0):
    ollama_model = "gemma3:27b"
    client = Client(host="http://host.docker.internal:11434")

    question_list=[]

    with open(f"../../data/{dataset}/qa_test.txt", "r", encoding="utf-8") as f:
        for n_total,line in enumerate(f):
            frage,antwort = line.split("|", 1)
            frage = frage.strip()
            antwort = antwort.strip()

            question_list.append((frage,antwort))

    n_total +=1
    n_correct = 0
    n_incorrect = 0

    with open(f"../../llama/{dataset}-ans.jsonl", "r", encoding="utf-8") as x, open(f"Evaluate-{dataset}.jsonl", "w", encoding="utf-8") as y:

        for i,line in enumerate(x):
            line = line.strip()

            row: Dict[str, Any] = json.loads(line)

            frage, antwort = question_list[i]

            prompt = LLM_AS_A_JUDGE_PROMPT.format(
                question=frage,
                gold_answer=antwort,
                generated_answer=row["answer"],
            )

            resp = client.chat(
                model=ollama_model,
                messages=[
                    {"role": "system", "content": "You are a strict grader. Output only CORRECT or INCORRECT."},
                    {"role": "user", "content": prompt},
                ],
                options={"temperature": float(temperature)},
            )

            judge_raw = resp["message"]["content"]
            
            print(f"Das ist der Ollama Output: {judge_raw}")

            new_row = {
            "judge_raw": judge_raw, "gold_answer":antwort, "gold_frage": frage,
            **row,
            }
            judge_raw = judge_raw.strip().split()[0]
            if judge_raw == "CORRECT":
                n_correct += 1
            elif judge_raw == "INCORRECT":
                n_incorrect += 1

            y.write(json.dumps(new_row, ensure_ascii=False) + "\n")

    acc = (n_correct / n_total) if n_total else 0.0
    print(f"Judged {n_total} items -> CORRECT={n_correct}, INCORRECT={n_incorrect}, accuracy={acc:.4f}")


if __name__ == "__main__":
    
    fire.Fire(main)
