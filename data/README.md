# InfoCABLE Knowledge Graph Construction (KGC)

Run all commands from `data/`. Neo4j connection: `config/default.neo4j.yaml`.

**1. Generate data**
```
python -m synthetic_data.synthetic_data_generation_english
```
Creates nodes and edge json data.

**2. Create triples**
```
python -m data.rdf_creation.rdf_main
```
Writes triple kb.txt file 
- `g.create_neo4j(config=cfg)` – imports the triples directly into Neo4j
- `g.createNeo4j_rdf(config=cfg)` – saves a Turtle file and imports it via the n10s plugin

**3. Import into Neo4j**

```
python -m neo4j_import_english
```

**4. Generate questions**
```
python -m questions.question_generation_english
```
