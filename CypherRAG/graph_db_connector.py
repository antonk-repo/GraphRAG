from neo4j import GraphDatabase


class GraphDBConnector:
    def __init__(self, uri: str, username: str, password: str):
        auth = (username, password)

        self.driver = GraphDatabase.driver(uri, auth=auth)

    def execute(self, query):
        with self.driver.session() as session:
            result = session.run(query)
            return [dict(record) for record in result]

    def close(self):
        self.driver.close()
