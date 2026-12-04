import re
from tqdm import tqdm
import json

from config import Config
from utils.db_connectors.graph_db_connector import GraphDBConnector
#from utils.text_encoders import BGEm3


def sanitize_string(value):
    value = value.replace("'", "")
    sanitized = re.sub(r"[^a-zA-Z0-9_']", "_", value).strip()
    if sanitized and not sanitized[0].isalpha():
        sanitized = f"n_{sanitized}"
    return sanitized

class Neo4jImporter:
    def __init__(self, config: Config, generate_embeddings=False, tog2=True):
        self.config = config

        self.graph_db = GraphDBConnector(config)
        self.generate_embedding = generate_embeddings
        self.tog2 = tog2

        #self.text_encoder = BGEm3()

    def run(self) -> None:
        node_data, edge_data = self.get_data()

        print("Clearing database...")
        self.clear_database()
        print("Creating nodes...")
        self.create_nodes(node_data)
        print("Creating edges...")
        self.create_edges(edge_data)

        if self.tog2:
            print("Creating self loops...")
            self.create_self_loops(node_data)

            print("Creating room and employee edges...")
            self.create_additional_edges(node_data)

        if self.generate_embedding:
            print("Creating indices...")
            self.create_indices()

    def get_data(self) -> tuple[list[dict], list[tuple[int, int]]]:
        with open(f"{self.config.DATA_PATH}/node_data.json", "r", encoding="utf-8") as f:
            node_data = json.load(f)

        with open(f"{self.config.DATA_PATH}/edge_data.json", "r", encoding="utf-8") as f:
            edge_data = json.load(f)

        return node_data, edge_data

    def clear_database(self) -> None:
        self.graph_db.execute("MATCH (n) DETACH DELETE n")

    def create_nodes(self, nodes: list[dict]) -> None:
        for node in tqdm(nodes):
            if "Name" not in node:
                continue

            description_text = f"{node['Komponententyp']} {node['Name']}"

            for key, value in node.items():
                if key != "Komponententyp" and  key != "Name":
                    description_text += f"\n- {key}: {value}"

            if self.generate_embedding:
                embedding = self.text_encoder.embed(description_text).tolist()[0]

            self.graph_db.execute(f"""
                CREATE ({sanitize_string(node['Name'])}:{node['Komponententyp']} {{
                    {f"identifier: '{node['Id']}'," if "Id" in node else ""} 
                    {", ".join([f'{key.replace(" ", "_")}: "{value}"' for key, value in node.items() if key != "Id"])}
                    {f", embedding: {embedding}" if self.generate_embedding else ""}, 
                    description: '{description_text}'
                }})""")

    def create_edges(self, tuples: list[tuple[int, int]]) -> None:
        for item in tqdm(tuples, total=len(tuples)):
            self.graph_db.execute(f"""
                MATCH (a {{ identifier: '{item[0]}' }}) 
                MATCH (b {{ identifier: '{item[1]}' }})
                MERGE (a)-[:verschaltet_mit]->(b) 
            """)

    def create_self_loops(self, nodes: list[dict]) -> None:
        for node in tqdm(nodes, total=len(nodes)):
            self.graph_db.execute(f"""
                MATCH (n {{ identifier: '{node["Id"]}' }})
                MERGE (n)-[:self_loop]->(n) 
            """)

    def create_additional_edges(self, nodes: list[dict]) -> None:
        for node in tqdm(nodes):
            if "Raum" in node:
                self.graph_db.execute(f"""
                    MATCH (n {{ identifier: '{node["Id"]}' }})
                    MATCH (m {{ Name: '{node["Raum"]}' }})
                    MERGE (n)-[:ist_in_raum]->(m) 
                """)
            if "Mitarbeiter" in node:
                self.graph_db.execute(f"""
                    MATCH (n {{ identifier: '{node["Id"]}' }})
                    MATCH (m {{ identifier: '{node["Mitarbeiter"]}' }})
                    MERGE (n)-[:gehört_mitarbeiter]->(m) 
                """)

    def create_indices(self):
        self.graph_db.execute("MATCH (n) SET n:Node")

        self.graph_db.execute(f"""
            CREATE VECTOR INDEX {self.config.NEO4j_INDEX_NAME} IF NOT EXISTS 
            FOR (n:Node) ON n.embedding
        """)

if __name__ == "__main__":
    cfg = Config(
        data_path="synthetic_data/generated",
        neo4j_yaml="config/default.neo4j.yaml"
    )

    Neo4jImporter(cfg, generate_embedding=False).run()
