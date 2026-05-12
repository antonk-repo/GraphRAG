from fastapi import FastAPI
import uvicorn
from pydantic import BaseModel
from pathlib import Path
from datetime import datetime
import json
import re

from cypher_rag import CypherRAG


class ChatInput(BaseModel):
    message: str


app = FastAPI()
rag = CypherRAG()


@app.post("/chat")
async def chat(chat_input: ChatInput):
    answer, cypher_query = rag.chat(chat_input.message)
    return {
        "generated_answer": answer,
        "context": cypher_query
    }



if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)