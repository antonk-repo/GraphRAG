import re
from unsloth import FastLanguageModel
from transformers import AutoTokenizer
from load_data_neo4j import fetch_data

import pandas as pd
import torch

model, tokenizer = FastLanguageModel.from_pretrained(
    model_name = "Azzedde/llama3.1-8b-text2cypher",
    max_seq_length = 2048,
    dtype = torch.float16,
    max_length = 2048,
    load_in_4bit = True,
)

# Example inference
cypher_prompt = """Generate Cypher statement to query a graph database.
    Use only the provided relationship types and properties in the schema. \n
    Schema: {schema} \n Question: {question}  \n Cypher output: 
"""

schema = """Node properties:
[(:TK_Anlage {name: TK_Anlage,indexes: [],constraints: []}), (:Node {name: Node,indexes: [embedding],constraints: []}), (:Schrank {name: Schrank,indexes: [],constraints: []}), (:Lautsprecher {name: Lautsprecher,indexes: [],constraints: []}), (:Station {name: Station,indexes: [],constraints: []}), (:Drucker {name: Drucker,indexes: [],constraints: []}), (:Telefax {name: Telefax,indexes: [],constraints: []}), (:Kamera {name: Kamera,indexes: [],constraints: []}), (:EGZUBEHOER {name: EGZUBEHOER,indexes: [],constraints: []}), (:Dose {name: Dose,indexes: [],constraints: []}), (:Telefon {name: Telefon,indexes: [],constraints: []}), (:Patchpanel {name: Patchpanel,indexes: [],constraints: []}), (:Bridge {name: Bridge,indexes: [],constraints: []})],"[[:verschaltet_mit {name: verschaltet_mit}] ]"
"""


def _postprocess_output_cypher(output_cypher: str) -> str:
    # Remove any explanation. E.g.  MATCH...\n\n**Explanation:**\n\n -> MATCH...
    # Remove cypher indicator. E.g.```cypher\nMATCH...```` --> MATCH...
    # Note: Possible to have both:
    #   E.g. ```cypher\nMATCH...````\n\n**Explanation:**\n\n --> MATCH...
    partition_by = "**Explanation:**"
    output_cypher, _, _ = output_cypher.partition(partition_by)
    output_cypher = output_cypher.strip("`\n")
    output_cypher = output_cypher.lstrip("cypher\n")
    output_cypher = output_cypher.strip("`\n ")
    return output_cypher

def extract_cypher(text):
    pattern = r"```cypher\n(.*?)\n```"
    match = re.search(pattern, text, re.DOTALL)

    if match:
        return match.group(1).strip()
    else:
        return None



questions = pd.read_csv(
    "../datasets/InfoCable/qa_test.txt",
    sep="|",
    header=None,
    names=["question", "answer"],
    engine="c",
)

questions["question"] = questions["question"].str.strip()
questions["answer"] = questions["answer"].str.strip()

questions = questions.head(5)


rows = []
for i, row in questions.iterrows():
    q = row["question"]
    print(f"Zeile {i}")

    input_text = cypher_prompt.format(schema=schema, question=q)
    inputs = tokenizer(input_text, return_tensors="pt").to("cuda")

    try:
        outputs = model.generate(**inputs, max_new_tokens=512, use_cache=True)
        output = tokenizer.decode(outputs[0])
    except Exception as e:
        print(f"Fehler bei Zeile {i}: {e}")
        output = ""
    
    #cypher_text = _postprocess_output_cypher(output)
    cypher_text = extract_cypher(output)

    print(f"Cypher Anfrage: {cypher_text}")

    if not cypher_text:
        cypher_rueckgabe = "Fehler"
        print(cypher_rueckgabe)
    else:
        cypher_rueckgabe = fetch_data(cypher_text)

    rows.append(
        {
            "question": q,
            "answer": row["answer"],
            "output": output,
            "cypher_text": cypher_text,
            "cypher_rueckgabe": cypher_rueckgabe
          
        }
    )

results = pd.DataFrame(rows)
results.to_csv("./text2cypher_infocable_raw_DEBUG.csv", index=False)
print("\nFertig, Ergebnisse in text2cypher_infocable_raw_DEBUG.csv")

