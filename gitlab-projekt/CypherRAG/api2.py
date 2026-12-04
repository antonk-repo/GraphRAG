from fastapi import FastAPI
import uvicorn
from pydantic import BaseModel
from pathlib import Path
from datetime import datetime
from neo4j.exceptions import Neo4jError

import json
import re

from cypher_rag import CypherRAG


class ChatInput(BaseModel):
    message: str


app = FastAPI()
rag = CypherRAG()


@app.post("/chat")
async def chat(chat_input: ChatInput):

    try:
        answer, cypher_result, cypher_query = rag.chat(chat_input.message)
        return {
            "generated_answer": answer,
            "context": cypher_result,
            "cypher_query": cypher_query
            }
    except Neo4jError as e:
        return {
            "generated_answer": None,
            "context": {"type": type(e).__name__,
                        "message": str(e)
            }
        }



if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8003)