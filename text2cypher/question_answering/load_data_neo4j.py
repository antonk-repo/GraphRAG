from neo4j import GraphDatabase
import json

URI = "bolt://host.docker.internal:7687"
AUTH = ("neo4j", "password")


def fetch_data(cyphertext:str):

    try:
        with GraphDatabase.driver(URI, auth=AUTH) as driver:
            driver.verify_connectivity()

            records, summary, keys = driver.execute_query(
            cyphertext,
                database_="neo4j",
            )

            labels_by_name: dict[str, str] = {}
            next_id = 1
            
            print(f"Das ist die Rückgabe der Datenbank: {records}")
            return records
    except:

        return  "Es gab einen Fehler beim Aufruf der Neo4j"

        
    