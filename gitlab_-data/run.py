from config import Config
from neo4j_import_english import Neo4jImporter
from questions import QuestionGenerator
from synthetic_data import SyntheticDataGenerator


def run():
    cfg = Config(
        data_path="generated",
        neo4j_yaml="config/argen.neo4j.yaml"
    )

    print("Generating synthetic data...")
    SyntheticDataGenerator(
        config=cfg
    ).run()

    print("Importing data to Neo4j...")
    Neo4jImporter(
        config=cfg,
        generate_embeddings=True
    ).run()

    print("Generating questions...")
    QuestionGenerator(
        config=cfg,
        include_property_questions=False,
        gnn_training=True
    ).run()

    QuestionGenerator(
        config=cfg,
        include_property_questions=True,
        gnn_training=False
    ).run()

if __name__ == "__main__":
    run()
