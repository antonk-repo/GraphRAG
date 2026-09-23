from neo4j import GraphDatabase


class GraphDBConnector:
    def __init__(self, uri: str, username: str, password: str):
        auth = (username, password)

        self.driver = GraphDatabase.driver(uri, auth=auth)

    def execute_notification(self, query, timeout=30):
        with self.driver.session() as session:
            result = session.run(query, timeout=timeout)
            records = [dict(record) for record in result]
            summary = result.consume()
            notifications = summary.gql_status_objects  or []
        return records, notifications
    
    def execute(self, query):
        with self.driver.session() as session:
            result = session.run(query)
            return [dict(record) for record in result]



    def close(self):
        self.driver.close()
