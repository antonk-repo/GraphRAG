import yaml
from pathlib import Path


class Config:
    def __init__(self, data_path: str, neo4j_yaml: str = "default.neo4j.yaml"):
        self.DATA_PATH = data_path
        Path(data_path).mkdir(parents=True, exist_ok=True)

        with open(neo4j_yaml, "r") as f:
            neo4j_cfg = yaml.safe_load(f)

        self.NEO4J_URI = neo4j_cfg.get("uri", "")
        self.NEO4J_USERNAME = neo4j_cfg.get("username", "")
        self.NEO4j_PASSWORD = neo4j_cfg.get("password", "")
        self.NEO4j_INDEX_NAME = neo4j_cfg.get("index_name", "")
