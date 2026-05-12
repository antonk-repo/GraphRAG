from ollama_llm import OllamaLLM
from graph_db_connector import GraphDBConnector
from prompts import SYSTEM_INSTRUCTIONS, USER_INSTRUCTIONS


class CypherRAG:
    def __init__(self):
        self.cypher_llm = OllamaLLM("http://10.10.184.217:11434/api/generate", "text-to-cypher-Gemma-3-27B")
        self.generation_llm = OllamaLLM("http://10.10.184.217:11434/api/generate")

        with open("schema.txt", "r", encoding="utf-8") as f:
            self.schema = f.read()

        self.graph_db = GraphDBConnector(
            uri="bolt://host.docker.internal:32859",
            username="neo4j",
            password="password"
        )

    def chat(self, message):
        cypher_prompt = f"""{SYSTEM_INSTRUCTIONS}
        
        {USER_INSTRUCTIONS.format(schema=self.schema, question=message)}"""

        cypher = self.cypher_llm.chat(cypher_prompt)
        cypher = cypher.replace("\\n", " ").replace("\n", " ").strip()

        print(cypher)
        cypher_result = self.graph_db.execute(cypher)
        try:
            cypher_result = self.graph_db.execute(cypher)
        except Exception:
            return {
                "generated_answer": "",
                "context": []
            }
        print(cypher_result)

        prompt = f"""You are a question answering assistant for an IT infrastructure documentation system.
                        Your job is to interpret query results from a Neo4j graph database and answer the user's original question in clear, natural language.

                        ## Instructions
                        - Answer the question directly and concisely based solely on the provided query results
                        - Do not mention Cypher, Neo4j, or technical database details in your answer unless the user explicitly asked about them
                        - If the results are empty, say that no data was found for the question
                        - If the results contain a list of items, summarize or enumerate them naturally
                        - Do not make up or infer data beyond what is present in the results

                        ## Original Question
                        {message}

                        ## Query Results
                        {cypher_result}

                        ## Answer
                        """

        answer = self.generation_llm.chat(prompt)

        return answer,cypher_result