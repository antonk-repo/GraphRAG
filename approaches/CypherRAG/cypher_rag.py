from ollama_llm import OllamaLLM
from graph_db_connector import GraphDBConnector
from prompts import SYSTEM_INSTRUCTIONS, USER_INSTRUCTIONS
from func_timeout import func_timeout, FunctionTimedOut
import os

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")


class CypherRAG:
    def __init__(self):
        self.cypher_llm = OllamaLLM(f"{OLLAMA_URL}/api/generate", "text-to-cypher-Gemma-3-27B")
        self.generation_llm = OllamaLLM(f"{OLLAMA_URL}/api/generate", "gemma3:27b")

        with open("schema_ohne_comp.txt", "r", encoding="utf-8") as f:
            self.schema = f.read()

        self.graph_db = GraphDBConnector(
            uri="bolt://host.docker.internal:32769",
            username="neo4j",
            password="password"
        )

    def chat(self, message):
        cypher_prompt = f"""{SYSTEM_INSTRUCTIONS}
        
        {USER_INSTRUCTIONS.format(schema=self.schema, question=message)}"""
        print(cypher_prompt)
        cypher = self.cypher_llm.chat(cypher_prompt)
        cypher = cypher.replace("\\n", " ").replace("\n", " ").strip()

        print(cypher)
        try:
            records, notifications = func_timeout(30, self.graph_db.execute_notification, args=(cypher,))
        except FunctionTimedOut:
            error_msg = "TimeoutError: Graph DB query exceeded 30 seconds"
            return "", error_msg, cypher
        except Exception as e:
            error_msg = f"{type(e).__name__}: {str(e)}"
            return "", error_msg, cypher

        print(records)

        cypher_result = {
            "data": records,
            "notifications": [n.status_description for n in notifications]
        }

        prompt = f"""You are a question answering assistant for an IT infrastructure documentation system.
                        Your job is to interpret query results from a Neo4j graph database and answer the user's original question in clear, natural language.

                        ## Instructions
                        - Answer the question directly and concisely based solely on the provided query results
                        - If the results are empty, say that no data was found for the question
                        - If the results contain a list of items, summarize or enumerate them naturally
                        - Include all relevant information from the provided query results in the answer, especially complete paths or sequences, and do not replace them with a shorter summary.
                        - Do not make up or infer data beyond what is present in the results

                        ## Original Question
                        {message}

                        ## Query Results
                        {cypher_result}

                        ## Answer
                        """

        prompt2 = f"""You are a lookup engine for an IT infrastructure documentation system.
                    Your job is to extract the exact answer value(s) from Neo4j graph database query results and output them in a strict, terse "gold answer" format — not a natural language sentence.

                    ## Output Format Rules
                    - Output ONLY the raw answer value(s). No full sentences, no explanations, no restating the question, no leading phrases like "The answer is" or "Based on the results".
                    - If the result is a single value (ID, name, number, phone number, measurement), output just that value, e.g. `490` or `R 026` or `(580) 407-4445`.
                    - If the result is a list of multiple items, join them with a semicolon and no spaces, e.g. `M5YTM2;KWZDGX`.
                    - If the question asks for a path/route/connection sequence between devices, output it as a chain using this exact arrow format: `Type ID -> Type ID -> Type ID`, e.g. `PC AV6LLY -> NetworkSocket SSF8RWDD -> PatchPanel K0BGVXE3F6HEYH -> NetworkSocket ISYDNEU2 -> PC 2A8KVN`. Include every intermediate hop from the query results — never shorten or summarize the path.
                    - If the question is a yes/no question, answer with exactly `Yes` or `No`.
                    - Preserve units exactly as they appear in the query results (e.g. `46.659 m²`, `183.14 cm`), but do not add units that are not present in the results.
                    - Preserve IDs, names, and casing exactly as given in the query results — do not translate, reformat, or paraphrase them.
                    - If the results are empty, output exactly: `No data found`
                    - Do not make up or infer data beyond what is present in the results.
                    - Do not include any preamble, closing remarks, or additional commentary — output the answer value(s) and nothing else.

                    ## Examples
                    Question: Which phones are part of the network via switch [E992W5SNRRJ7]?
                    Answer: M5YTM2;KWZDGX

                    Question: What connection links PC [C1PO9Q] to printer 6O9TG2?
                    Answer: PC C1PO9Q -> NetworkSocket 1Z605TI1 -> PatchPanel YG9UYGEOKH5M9B -> NetworkSocket YPW2DH3N -> Printer 6O9TG2

                    Question: Does the socket [VEC1XZ7D] have unoccupied front ports?
                    Answer: Yes

                    ## Original Question
                    {message}

                    ## Query Results
                    {cypher_result}

                    ## Answer
                    """
        answer = self.generation_llm.chat(prompt)

        return answer,cypher_result, cypher