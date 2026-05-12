import re
import torch
import pandas as pd

from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
)
from load_data_neo4j import fetch_data

# ---------------------------------------------------
# Prompt, Helper-Funktionen
# ---------------------------------------------------

instruction = (
    "Generate Cypher statement to query a graph database. "
    "Use only the provided relationship types and properties in the schema. \n"
    "Schema: {schema} \n Question: {question}  \n Cypher output: "
)

def prepare_chat_prompt(question, schema) -> list[dict]:
    return [
        {
            "role": "user",
            "content": instruction.format(schema=schema, question=question),
        }
    ]

def _postprocess_output_cypher(output_cypher: str) -> str:
    # Remove explanation
    partition_by = "**Explanation:**"
    output_cypher, _, _ = output_cypher.partition(partition_by)
    # Remove ```cypher ... ``` Hülle
    output_cypher = output_cypher.strip("`\n")
    output_cypher = output_cypher.lstrip("cypher\n")
    output_cypher = output_cypher.strip("`\n ")
    return output_cypher

def extract_cypher(text: str):
    pattern = r"```cypher\n(.*?)\n```"
    match = re.search(pattern, text, re.DOTALL)
    if match:
        return match.group(1).strip()
    else:
        return None

# ---------------------------------------------------
# Modell laden
# ---------------------------------------------------

model_name = "neo4j/text2cypher-gemma-2-9b-it-finetuned-2024v1"

bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_use_double_quant=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.bfloat16,
)

tokenizer = AutoTokenizer.from_pretrained(model_name)

model_generate_parameters = {
    "top_p": 0.9,
    "temperature": 0.2,
    "max_new_tokens": 512,
    "do_sample": True,
    "pad_token_id": tokenizer.eos_token_id,
}

model = AutoModelForCausalLM.from_pretrained(
    model_name,
    quantization_config=bnb_config,
    torch_dtype=torch.bfloat16,
    attn_implementation="eager",
    low_cpu_mem_usage=True,
)

# ---------------------------------------------------
# Daten laden
# ---------------------------------------------------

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

schema = """Node properties:
[(:TK_Anlage {name: TK_Anlage,indexes: [],constraints: []}), (:Node {name: Node,indexes: [embedding],constraints: []}), (:Schrank {name: Schrank,indexes: [],constraints: []}), (:Lautsprecher {name: Lautsprecher,indexes: [],constraints: []}), (:Station {name: Station,indexes: [],constraints: []}), (:Drucker {name: Drucker,indexes: [],constraints: []}), (:Telefax {name: Telefax,indexes: [],constraints: []}), (:Kamera {name: Kamera,indexes: [],constraints: []}), (:EGZUBEHOER {name: EGZUBEHOER,indexes: [],constraints: []}), (:Dose {name: Dose,indexes: [],constraints: []}), (:Telefon {name: Telefon,indexes: [],constraints: []}), (:Patchpanel {name: Patchpanel,indexes: [],constraints: []}), (:Bridge {name: Bridge,indexes: [],constraints: []})],"[[:verschaltet_mit {name: verschaltet_mit}] ]"
"""

# ---------------------------------------------------
# Inferenz-Schleife
# ---------------------------------------------------

rows = []

for i, row in questions.iterrows():
    q = row["question"]
    print(f"Zeile {i}")

    chat = prepare_chat_prompt(question=q, schema=schema)
    prompt = tokenizer.apply_chat_template(
        chat,
        add_generation_prompt=True,
        tokenize=False,
    )

    inputs = tokenizer(prompt, return_tensors="pt", padding=True)
    inputs = inputs.to(model.device)

    model.eval()
    try:
        with torch.no_grad():
            tokens = model.generate(**inputs, **model_generate_parameters)
            # Generated Teil hinter dem Prompt
            tokens = tokens[:, inputs.input_ids.shape[1]:]
            raw_outputs = tokenizer.batch_decode(tokens, skip_special_tokens=True)
            outputs = [_postprocess_output_cypher(o) for o in raw_outputs]
    except Exception as e:
        print(f"Fehler bei Zeile {i}: {e}")
        outputs = [""]

    # Hier nur den ersten Output verwenden
    first_output = outputs[0] if outputs else ""
    cypher_text = extract_cypher(first_output) or first_output  # falls kein ```cypher```-Block

    print(f"Cypher Anfrage: {cypher_text}")

    if not cypher_text:
        cypher_rueckgabe = "Fehler"
        print(cypher_rueckgabe)
    else:
        cypher_rueckgabe = fetch_data(cypher_text)

    rows.append(
        {
            "question": q,
            "llm"
            "answer": row["answer"],
            "output": first_output,
            "cypher_text": cypher_text,
            "cypher_rueckgabe": cypher_rueckgabe,
        }
    )

results = pd.DataFrame(rows)
results.to_csv("./text2cypher_infocable_raw_DEBUG.csv", index=False)
print("\nFertig, Ergebnisse in text2cypher_infocable_raw_DEBUG.csv")
