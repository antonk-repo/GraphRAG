# GraphRAG

- **ToG** in `approaches/TOG-1`
- **DualR** in `approaches/DualR`
- **Text2Cypher** in `approaches/CypherRAG`

Jeder Ansatz läuft als kleine FastAPI mit einem `/chat`-Endpunkt. `approaches/Gateway` schickt die Testfragen an alle drei und wertet die Antworten aus.

In `data` liegt der Code zur Daten- und Tripel-Erzeugung.

## Datenerzeugung und Neo4j-Upload

Alle Befehle werden aus `data/` ausgeführt.

1. Synthetische Daten erzeugen: `python -m synthetic_data.synthetic_data_generation_english`
2. Daraus Tripel bauen (`kb.txt`): `python -m data.rdf_creation.rdf_main`
3. In Neo4j importieren: `python -m neo4j_import_english`
4. Fragen generieren: `python -m questions.question_generation_english`

## Think-on-Graph (ToG)

Angepasste Version von [IDEA-FinAI/ToG](https://github.com/IDEA-FinAI/ToG).

```bash
cd approaches/TOG-1/ToG/ToG
python main_infocable.py
```

Die API läuft auf Port 8001. Parameter wie Suchbreite und -tiefe stehen direkt in `build_args()` in `main_infocable.py`. Die Prompts liegen in `prompt_list.py`.

## DualR

Angepasste Version von [leolouis14/DualR](https://github.com/leolouis14/DualR)

Die Fragen werden vorher mit `BAAI/bge-m3` eingebettet.

Alle Schritte laufen in `approaches/DualR`:

1. Embeddings erzeugen: `cd llama && bash getemb.sh`
2. GNN trainieren: `cd explore && python train.py --dataset InfoCable2`
3. API starten: `python api.py`. Sie läuft auf Port 8002 und nutzt das trainierte Modell aus `explore/`.

Die Daten (Tripel und Fragen) liegen in `data/`, die Embeddings in `embedding/`. Wegen der Größe fehlt InfoCable2-rel.npy im repo.


## Text2Cypher (CypherRAG)


1. Neo4j starten und den Graphen mit `neo4j_import.ipynb` oder `neo4j_import_extended_information.ipynb` importieren. 
2. `python api2.py` ausführen
Welches Schema das Modell bekommt, legt `cypher_rag.py` fest. Mit `generate_schema.ipynb` kann man das Schema neu aus der Datenbank erzeugen.

## Gateway und Auswertung

`approaches/Gateway/start_everything.py` liest die Fragen aus `qa_test.txt` und schickt sie nacheinander an CypherRAG, ToG und DualR.

Die Notebooks liegen in `approaches/Gateway/evaluation`:

- `evaluation.ipynb` bewertet die Antworten mit einem LLM als Judge
- `hop_analysis.ipynb` ermittelt über Neo4j, wie viele Hops jede Frage braucht
- `analysis.ipynb` enthält die finale Auswertung mit Scores und Fehlerarten
