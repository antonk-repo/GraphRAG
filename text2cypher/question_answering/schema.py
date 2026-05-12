#!/usr/bin/env python3
"""
Erzeugt ein erweitertes Schema für eine Neo4j-Datenbank mit neo4j-graphrag
im gleichen Stil wie im Text2Cypher-Beispiel (node_props, rel_props, relationships, metadata).
"""

import json
from neo4j import GraphDatabase
from neo4j_graphrag.schema import get_structured_schema, format_schema

# === Verbindungsdaten anpassen ===
NEO4J_URI = "bolt://host.docker.internal:7687"
NEO4J_USER = "neo4j"
NEO4J_PASSWORD = "password"
NEO4J_DATABASE = "neo4j"  # ggf. anpassen, falls du mehrere DBs nutzt


def main():
    # Neo4j-Driver erstellen
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

    # Driver wird über 'with' sauber geschlossen
    with driver:
        # is_enhanced=True -> so ein Schema wie in deinem Beispiel
        schema_dict = get_structured_schema(
            driver=driver,
            is_enhanced=True,        # erweitert: mit values / min / max etc.
            database=NEO4J_DATABASE,
            timeout=60.0,
            sanitize=True,          # große Listen / Embeddings werden gekürzt
        )

        # Als JSON ausgeben – entspricht grob deinem Beispiel-Dict
        print("=== STRUCTURED SCHEMA (JSON) ===")
        print(json.dumps(schema_dict, indent=2, ensure_ascii=False))

        # Zusätzlich: hübsch formatiert wie im Markdown-Text des Beispiels
        print("\n=== FORMATTED SCHEMA (TEXT) ===")
        formatted = format_schema(schema_dict, is_enhanced=True)
        print(formatted)


if __name__ == "__main__":
    main()
