import re
from unsloth import FastLanguageModel
from transformers import AutoTokenizer
from load_data_neo4j import fetch_data
from peft import PeftModel, PeftConfig
import torch
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
)
import pandas as pd
import torch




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
    dtype=torch.bfloat16,
    attn_implementation="eager",
    low_cpu_mem_usage=True,
)

def _postprocess_output_cypher(output_cypher: str) -> str:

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

#questions = questions.head(5)

schema = """
	Node properties:
	- **Node**
	  - `description`: STRING Example: "Dose G102-E2-14-G15/16  - Befestigung: ke - Raum: "
	  - `identifier`: INTEGER Min: 0, Max: 1227
	  - `name`: STRING Example: "G102-E2-14-G15/16"
	- **EGZUBEHOER**
	  - `description`: STRING Example: "EGZUBEHOER S13_NAS01_HD02"
	  - `identifier`: INTEGER Min: 687, Max: 954
	  - `name`: STRING Example: "S13_NAS01_HD02"
	- **Station**
	  - `identifier`: INTEGER Min: 426, Max: 686
	  - `name`: STRING Example: "C20351"
	  - `description`: STRING Example: "Station C20351  - Raum: R 280 (9.1)"
	- **Drucker**
	  - `identifier`: INTEGER Min: 983, Max: 1001
	  - `name`: STRING Example: "Dr1041_R482"
	  - `description`: STRING Example: "Drucker Dr1041_R482  - Typ: Farbtinte - Leistungsa"
	- **Telefax**
	  - `identifier`: INTEGER Min: 421, Max: 425
	  - `name`: STRING Available options: ['Fx1002', 'Fx1003', 'Fx1012', 'Fx1015', 'Fx3001']
	  - `description`: STRING Available options: ['Telefax Fx1002  - Raum: R 210 (8.5)', 'Telefax Fx1003  - Raum: R 232 (5.1)', 'Telefax Fx1012  - Raum: R 417 (SD 1.3)', 'Telefax Fx1015  - Raum: R 480 (Büro BL 3.1)', 'Telefax Fx3001  - Raum: R 312 (Büro PL 11.2)']
	- **Dose**
	  - `description`: STRING Example: "Dose G102-E2-14-G15/16  - Befestigung: ke - Raum: "
	  - `identifier`: INTEGER Min: 0, Max: 378
	  - `name`: STRING Example: "G102-E2-14-G15/16"
	- **Patchpanel**
	  - `description`: STRING Example: "Patchpanel G102-U1-01-HE29-Q  - HRM in mm: 44.45 -"
	  - `identifier`: INTEGER Min: 1002, Max: 1162
	  - `name`: STRING Example: "G102-U1-01-HE29-Q"
	- **Bridge**
	  - `description`: STRING Example: "Bridge G102-E2-14-HE24-SW02"
	  - `identifier`: INTEGER Min: 380, Max: 420
	  - `name`: STRING Example: "G102-E2-14-HE24-SW02"
	- **Telefon**
	  - `identifier`: INTEGER Min: 1163, Max: 1176
	  - `name`: STRING Example: "T001-Te1006"
	  - `description`: STRING Example: "Telefon T001-Te1006  - Typ: Schnur - Signal: d - W"
	- **TK_Anlage**
	  - `description`: STRING Available options: ['TK_Anlage G102-U1-05R-HE20-TK']
	  - `identifier`: INTEGER Min: 379, Max: 379
	  - `name`: STRING Available options: ['G102-U1-05R-HE20-TK']
	- **Lautsprecher**
	  - `description`: STRING Example: "Lautsprecher G102-E2-LS204  - Nennleistung: 6.0 - "
	  - `identifier`: INTEGER Min: 1205, Max: 1227
	  - `name`: STRING Example: "G102-E2-LS204"
	- **Kamera**
	  - `description`: STRING Example: "Kamera G102-AB-KM005  - Brennweite von: 2.8 - Bren"
	  - `identifier`: INTEGER Min: 1177, Max: 1204
	  - `name`: STRING Example: "G102-AB-KM005"
	- **Schrank**
	  - `identifier`: INTEGER Min: 955, Max: 982
	  - `name`: STRING Example: "G102-E3-17"
	  - `description`: STRING Example: "Schrank G102-E3-17  - Typ: Standschrank - HRM mm: "
	Relationship properties:
	
	The relationships:
	(:Node)-[:verschaltet_mit]->(:Node)
	(:Node)-[:verschaltet_mit]->(:Patchpanel)
	(:Node)-[:verschaltet_mit]->(:Telefon)
	(:Node)-[:verschaltet_mit]->(:Station)
	(:Node)-[:verschaltet_mit]->(:Drucker)
	(:Node)-[:verschaltet_mit]->(:Telefax)
	(:Node)-[:verschaltet_mit]->(:Bridge)
	(:Node)-[:verschaltet_mit]->(:Kamera)
	(:Node)-[:verschaltet_mit]->(:EGZUBEHOER)
	(:Node)-[:verschaltet_mit]->(:Dose)
	(:Node)-[:verschaltet_mit]->(:Lautsprecher)
	(:EGZUBEHOER)-[:verschaltet_mit]->(:Node)
	(:EGZUBEHOER)-[:verschaltet_mit]->(:Patchpanel)
	(:EGZUBEHOER)-[:verschaltet_mit]->(:EGZUBEHOER)
	(:EGZUBEHOER)-[:verschaltet_mit]->(:Bridge)
	(:EGZUBEHOER)-[:verschaltet_mit]->(:Dose)
	(:Station)-[:verschaltet_mit]->(:Node)
	(:Station)-[:verschaltet_mit]->(:Dose)
	(:Station)-[:verschaltet_mit]->(:Bridge)
	(:Station)-[:verschaltet_mit]->(:Station)
	(:Station)-[:verschaltet_mit]->(:Patchpanel)
	(:Drucker)-[:verschaltet_mit]->(:Node)
	(:Drucker)-[:verschaltet_mit]->(:Dose)
	(:Drucker)-[:verschaltet_mit]->(:EGZUBEHOER)
	(:Drucker)-[:verschaltet_mit]->(:Station)
	(:Telefax)-[:verschaltet_mit]->(:Node)
	(:Telefax)-[:verschaltet_mit]->(:Dose)
	(:Dose)-[:verschaltet_mit]->(:Node)
	(:Dose)-[:verschaltet_mit]->(:Patchpanel)
	(:Dose)-[:verschaltet_mit]->(:Telefon)
	(:Dose)-[:verschaltet_mit]->(:Station)
	(:Dose)-[:verschaltet_mit]->(:Drucker)
	(:Dose)-[:verschaltet_mit]->(:Telefax)
	(:Dose)-[:verschaltet_mit]->(:Bridge)
	(:Dose)-[:verschaltet_mit]->(:Kamera)
	(:Dose)-[:verschaltet_mit]->(:EGZUBEHOER)
	(:Patchpanel)-[:verschaltet_mit]->(:Node)
	(:Patchpanel)-[:verschaltet_mit]->(:Patchpanel)
	(:Patchpanel)-[:verschaltet_mit]->(:Dose)
	(:Patchpanel)-[:verschaltet_mit]->(:Bridge)
	(:Patchpanel)-[:verschaltet_mit]->(:Station)
	(:Patchpanel)-[:verschaltet_mit]->(:Kamera)
	(:Patchpanel)-[:verschaltet_mit]->(:EGZUBEHOER)
	(:Bridge)-[:verschaltet_mit]->(:Node)
	(:Bridge)-[:verschaltet_mit]->(:Patchpanel)
	(:Bridge)-[:verschaltet_mit]->(:Dose)
	(:Bridge)-[:verschaltet_mit]->(:Bridge)
	(:Bridge)-[:verschaltet_mit]->(:EGZUBEHOER)
	(:Bridge)-[:verschaltet_mit]->(:Station)
	(:Telefon)-[:verschaltet_mit]->(:Node)
	(:Telefon)-[:verschaltet_mit]->(:Dose)
	(:TK_Anlage)-[:verschaltet_mit]->(:Node)
	(:TK_Anlage)-[:verschaltet_mit]->(:Patchpanel)
	(:TK_Anlage)-[:verschaltet_mit]->(:Bridge)
	(:Lautsprecher)-[:verschaltet_mit]->(:Node)
	(:Lautsprecher)-[:verschaltet_mit]->(:Lautsprecher)
	(:Kamera)-[:verschaltet_mit]->(:Node)
	(:Kamera)-[:verschaltet_mit]->(:Patchpanel)
	(:Kamera)-[:verschaltet_mit]->(:Dose)
	


    """

instruction = (
  		"""Generate a Cypher statement to query a graph database.
Use only the relationship types, labels, and properties defined in the provided schema.

Important instructions:
- Do NOT guess or infer the label of any node. 
  Only use labels explicitly mentioned in the question.
- Always return only the `name` of the node(s) that answer the question.
- Multiple results may exist, so return all matching `name` values.
- Follow relationship directions exactly as defined in the schema.

Schema:
{schema}

Question:
{question}

Cypher output:
	"""

)
def extract_cypher2(output: str) -> str:
    if "**Explanation:**" in output:
        output, _, _ = output.partition("**Explanation:**")

    output = re.sub(
        r"<explanation>.*?</explanation>",
        "",
        output,
        flags=re.DOTALL | re.IGNORECASE,
    ).strip()

    m = re.search(
        r"```(?:cypher)?\s*(.*?)```",
        output,
        flags=re.DOTALL | re.IGNORECASE,
    )
    if m:
        return m.group(1).strip()

    for line in output.splitlines():
        line = line.strip(" `")
        upper = line.upper()
        if upper.startswith(("MATCH ", "WITH ", "CALL ", "UNWIND ", "MERGE ", "RETURN ")):
            return line

    return output.strip()



def prepare_chat_prompt(question, schema) -> list[dict]:
    chat = [
        {
            "role": "user",
            "content": instruction.format(
                schema=schema, question=question
            ),
        }
    ]
    return chat

rows = []
for i, row in questions.iterrows():
    q = row["question"]
    print(f"Zeile {i}")

    input_text = prepare_chat_prompt(question=q, schema=schema)
    prompt = tokenizer.apply_chat_template(input_text, add_generation_prompt=True, tokenize=False)

    inputs = tokenizer(prompt, return_tensors="pt", padding=True).to("cuda")
    model.eval()

    try:
        with torch.no_grad():
            tokens = model.generate(**inputs, **model_generate_parameters)
            tokens = tokens[:, inputs.input_ids.shape[1] :]
            raw_outputs = tokenizer.batch_decode(tokens, skip_special_tokens=True)
        output = raw_outputs[0] 
        cypher_text = extract_cypher2(output)
        
    except Exception as e:
        print(f"Fehler bei Zeile {i}: {e}")
        output = ""
    
    #cypher_text = extract_cypher(output)
    #cypher_text = _postprocess_output_cypher(output)

    print(f"Cypher Anfrage: {cypher_text}")

    if cypher_text is None:
        cypher_rueckgabe = "Fehler"
        print(cypher_rueckgabe)
    else:
        cypher_rueckgabe = fetch_data(cypher_text)


    rows.append(
        {
            "question": q,
            "1": input_text,
            "2": prompt,
            "answer": row["answer"],
            "output": output,
            "cypher_text": cypher_text,
            "cypher_rueckgabe": cypher_rueckgabe
          
        }
    )

results = pd.DataFrame(rows)
results.to_csv("./text2cypher_infocable_raw_DEBUG.csv", index=False)
print("\nFertig, Ergebnisse in text2cypher_infocable_raw_DEBUG.csv")




