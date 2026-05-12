from neo4j import GraphDatabase
import json

URI = "bolt://host.docker.internal:7687"
AUTH = ("neo4j", "password")


OUTPUT_TXT = "./dual_reasoning/DualR/data/InfoCable/kb.txt"
LABELS_JSON = "./dual_reasoning/DualR/data/node_labels.json"

with GraphDatabase.driver(URI, auth=AUTH) as driver:
    driver.verify_connectivity()

    records, summary, keys = driver.execute_query(
        """
        MATCH (a)-[r]->(b)
        RETURN
            a.original_name AS startknoten,
            labels(a)[1..] AS startknoten_label,
            type(r) AS relation,
            b.original_name AS endknoten,
            labels(b)[1..] AS endknoten_label;
        """,
        database_="neo4j",
    )

    labels_by_name: dict[str, str] = {}
    next_id = 1
    
    for record in records:
        for name_key, label_key in (("startknoten", "startknoten_label"),("endknoten", "endknoten_label")):
            name = record[name_key]
            labels = record[label_key]
            labels_by_name[name] = labels

    with open(LABELS_JSON, "w", encoding="utf-8") as f:
        json.dump(labels_by_name, f, ensure_ascii=False, indent=2)
        print("erstellt")


    for record in records:
        s_node = record["startknoten"]
        relation = record["relation"].replace("_", " ")
        e_node = record["endknoten"]
        line = f"{s_node} | {relation} | {e_node}"

        with open(OUTPUT_TXT, "a", encoding="utf-8") as f:
            f.write(line +"\n")

    
    