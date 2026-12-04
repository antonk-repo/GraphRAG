from tqdm import tqdm
import requests
import json

data = []

with open("qa_test.txt", "r", encoding="utf-8") as fin:
    for line in fin:
        line = line.strip()
        if not line:
            continue

        question, answer = line.split("|", 1)

        reference_answer = [
            a.strip()
            for a in answer.split(";")
            if a.strip()
        ]

        data.append({
            "question": question.strip(),
            "reference_answer": reference_answer
        })



url = "http://127.0.0.1:8003/chat"

results = []

for item in tqdm(data):
    response = requests.post(
        url,
        json={"message": item["question"]}
    )

    response_data = response.json()

    record = {
        "question": item["question"],
        "reference_answer": item["reference_answer"],
        "generated_answer": response_data.get("generated_answer"),
        "context": response_data.get("context"),
        "cypher_query": response_data.get("cypher_query")
    }

    results.append(record)

    print(response_data)


    with open("T2C_response_ohne_node_schema.json", "w", encoding="utf-8") as fout:
        json.dump(results, fout, ensure_ascii=False, indent=4)
"""


url = "http://127.0.0.1:8001/chat"

results = []
for item in tqdm(data):
    response = requests.post(url,json={"message":item["question"]})
    response_data = response.json() 

    if response_data is None:
        response_data = {
            "generated_answer": "Keine Antwort gefunden",
            "context": [],
            "reasoning_trace": []
        }

    ordered_record = {
        "Question": item["question"],
        "reference_answer": item["reference_answer"],
        "generated_answer": response_data.get("generated_answer"),
        "context": response_data.get("context"),
        "reasoning_trace": response_data.get("reasoning_trace"),   # ← neu
    }
    results.append(ordered_record)

    print(response_data)


    with open("TOG_comp_changed_args.json", "w", encoding="utf-8") as fout:
        json.dump(results, fout, ensure_ascii=False, indent=4)


url = "http://127.0.0.1:8002/chat"

results = []

for item in tqdm(data):
    response = requests.post(url,json={"message":item["question"]})
    response_data = response.json() 

    if response_data is None:
        response_data = {
            "generated_answer": "Keine Antwort gefunden",
            "context": []
        }

    ordered_record = {
        "Question": item["question"],
        "reference_answer": item["reference_answer"],
        "generated_answer": response_data.get("generated_answer"),
        "context": response_data.get("context"),
    }
    results.append(ordered_record)


    
    with open("DualR_response_8_cand_6_layer_160epochs.json", "w", encoding="utf-8") as fout:
        json.dump(results, fout, ensure_ascii=False, indent=4)

"""