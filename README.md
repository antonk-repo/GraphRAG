# InfoCABLE Knowledge Graph Construction (KGC)

This repository contains code and data for exploring knowledge graph construction and (Graph)RAG systems powered by InfoCABLE data. 

## Generation pipeline

The generation pipeline creates (raw) synthetic IT infrastructure data, imports it into Neo4j, and generates question/answer datasets. 
It can be run by executing `run.py`. 
Depending on your use case, you may need to change some configurations in the file:

- The Neo4j connection settings can be adjusted by providing an appropriate `neo4j.yaml`
- The `generate_embeddings` parameter of the `Neo4jImporter` must be set to `True` if the target is the hybrid RAG model
- The `include_property_questions` and `gnn_training` parameters of the `QuestionGeneration` can be adjusted according to whether you are training a GNN or require end-to-end RAG evaluation benchmarks  