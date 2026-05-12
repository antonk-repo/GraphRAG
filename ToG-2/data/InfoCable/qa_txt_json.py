import json

PATH_IN = "./qa_test.txt"
PATH_OUT = "./qa_test2.json"

out = []
qid = 1

with open(PATH_IN, "r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if not line:
            continue

        # Splitte nur am ersten "|", falls in der Frage mal eins vorkommt
        if "|" in line:
            left, right = line.split("|", 1)
            question = left.strip()
            expected = right.strip()
        else:
            question = line.strip()
            expected = ""

        obj = {"id": f"q{qid}", "question": question}
        """
        if expected:  
            obj["expected"] = expected
    """
        out.append(obj)
        qid += 1
    

with open(PATH_OUT, "w", encoding="utf-8") as f:
    for obj in out:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")

print(f"Wrote {len(out)} lines to {PATH_OUT}")
