from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import httpx
import uvicorn



app = FastAPI()


class ChatInput(BaseModel):
    message: str


@app.post("/tog")
async def call_tog(chat_input: ChatInput):
    async with httpx.AsyncClient(timeout=None) as client:

        response = await client.post(
                "http://127.0.0.1:8001/chat",  # interne ToG-API
                json={"message": chat_input.message}
            )
    response.raise_for_status()
    return response.json()

@app.post("/cypher")
async def call_tog(chat_input: ChatInput):
    async with httpx.AsyncClient(timeout=None) as client:

        response = await client.post(
                "http://127.0.0.1:8002/chat",  # interne ToG-API
                json={"message": chat_input.message}
            )
    response.raise_for_status()
    return response.json()


@app.post("/DualR")
async def call_tog(chat_input: ChatInput):
    async with httpx.AsyncClient(timeout=None) as client:

        response = await client.post(
                "http://127.0.0.1:8003/chat",  # interne ToG-API
                json={"message": chat_input.message}
            )
    response.raise_for_status()
    return response.json()


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)