from neo4j import GraphDatabase

from config import Config


class GraphDBConnector:
    def __init__(self, config: Config):
        uri = config.NEO4J_URI
        auth = (config.NEO4J_USERNAME, config.NEO4j_PASSWORD)

        self.driver = GraphDatabase.driver(uri, auth=auth)

    def execute(self, query):
        with self.driver.session() as session:
            result = session.run(query)
            return [dict(record) for record in result]

    def close(self):
        self.driver.close()
