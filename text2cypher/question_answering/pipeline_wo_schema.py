from unsloth import FastLanguageModel
import torch
import re
import pandas as pd

# -------------------------------
# 1) System-Prompt
# -------------------------------
system = """Given an input question, convert it to a Cypher query.
To translate a question into a Cypher query, please follow these steps:

1. Identify the key entities and relationships mentioned in the natural language question. Map these to the corresponding node labels, relationship types, and properties in the graph schema.
2. Think through how to construct a Cypher query to retrieve the requested information step-by-step. Focus on:
   - Identifying the starting node(s) 
   - Traversing the necessary relationships
   - Filtering based on property values
   - Returning the requested information
Feel free to use multiple MATCH, WHERE, and RETURN clauses as needed.
3. Explain how your Cypher query will retrieve the necessary information from the graph to answer the original question. Provide this explanation inside <explanation> tags.
4. Once you have finished explaining, construct the Cypher query inside triple backticks ```cypher```.

Remember, the goal is to construct a Cypher query that will retrieve the relevant information to answer the question based on the given graph schema.
Carefully map the entities and relationships in the question to the nodes, relationships, and properties in the schema.
Additional instructions:
1. **Array Length**: Always use `size(array)` instead of `length(array)` to get the number of elements in an array.
2. **Implicit aggregations**: Always use intermediate WITH clause when performing aggregations.
3. **Target Neo4j version is 5**: Use Cypher syntax for Neo4j version 5 and above. Do not use any deprecated syntax.

Question: {question}
"""

model_name = "Azzedde/llama3.1-8b-text2cypher"

max_seq_length = 2048
dtype = None          
load_in_4bit = True   

print("Lade Modell mit Unsloth...")
model, tokenizer = FastLanguageModel.from_pretrained(
    model_name=model_name,
    max_seq_length=max_seq_length,
    dtype=dtype,
    load_in_4bit=load_in_4bit,
)
FastLanguageModel.for_inference(model)

device = "cuda" if torch.cuda.is_available() else "cpu"
print("Device:", device)

# -------------------------------
# 3) Einzelseiten-Generation
# -------------------------------
def generate_answer(question: str) -> str:
    prompt = system.format(question=question)
    inputs = tokenizer(prompt, return_tensors="pt").to(device)
    outputs = model.generate(
        **inputs,
        max_new_tokens=256,
        use_cache=True,
    )
    text = tokenizer.decode(outputs[0], skip_special_tokens=True)
    return text

# -------------------------------
# 4) CSV einlesen
# -------------------------------
questions = pd.read_csv(
    "../datasets/InfoCable/qa_test.txt",
    sep="|",
    header=None,
    names=["question", "answer"],
    engine="c",
)

questions["question"] = questions["question"].str.strip()
questions["answer"] = questions["answer"].str.strip()

# Debug: C20258 prüfen
mask = questions["question"].str.contains("C20258", na=False)
print("C20258-Zeile:")
print(questions[mask])
print("Frage:", questions[mask].iloc[0]["question"])
print("Antwort:", questions[mask].iloc[0]["answer"])

# Für den Anfang nur ein paar Zeilen
questions = questions.head(5)

# -------------------------------
# 5) Parser
# -------------------------------
def extract_cypher(text):
    pattern = r"```cypher\n(.*?)\n```"
    match = re.search(pattern, text, re.DOTALL)
    return match.group(1).strip() if match else None

def extract_explanation(text):
    pattern = re.compile(r'<explanation>(.*?)</explanation>', re.DOTALL)
    match = pattern.search(text)
    return match.group(1).strip() if match else None

# -------------------------------
# 6) Loop über Fragen
# -------------------------------
rows = []
for i, row in questions.iterrows():
    q = row["question"]
    print("\n==============================")
    print(f"Frage {i}: {q}")
    try:
        output = generate_answer(q)
        print("ROHES MODEL-OUTPUT (Ausschnitt):")
        print(output, "...\n")
    except Exception as e:
        print(f"Fehler bei Zeile {i}: {e}")
        output = ""

    rows.append(
        {
            "question": q,
            "answer": row["answer"],
            "output": output,
          
        }
    )

results = pd.DataFrame(rows)
results.to_csv("./text2cypher_infocable_raw_DEBUG.csv", index=False)
print("\nFertig, Ergebnisse in text2cypher_infocable_raw_DEBUG.csv")
