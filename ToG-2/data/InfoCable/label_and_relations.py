from neo4j import GraphDatabase

URI = "bolt://host.docker.internal:7687"
AUTH = ("neo4j", "password")

OUT_JSONL = "node_infos.jsonl"

QUERY = """
MATCH (n)
RETURN n.name AS name
"""

with GraphDatabase.driver(URI, auth=AUTH) as driver:
    driver.verify_connectivity()
    records, _, _ = driver.execute_query(QUERY, database_="neo4j")

    names = [r["name"] for r in records]

        

with GraphDatabase.driver(URI, auth=AUTH) as driver:
    driver.verify_connectivity()
    records, _, _ = driver.execute_query(
        """
        



        """
              
        
        
        , database_="neo4j")

    names = [r["name"] for r in records]
