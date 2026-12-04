# --- DOCKER CONTAINER SETUP ---
# --- Open port 8000 on your container ---
#
# Commit the container's current state to a new image
# docker commit <container_id> <updated_container_id>

# Stop the old container
# docker stop <container_id>

# Run a new container with the port mapped (-p <host_post>:<container_port>)
# docker run -d --gpus all -P --add-host=host.docker.internal:host-gateway -p 13121:8000 --name <updated_container_name> <updated_container_id>

from fastapi import FastAPI
import uvicorn
import torch
import numpy as np

from pydantic import BaseModel

from llama.question_encoder import QuestionEncoder
from llama.example_chat_completion_ollama import main

from pathlib import Path
import os

class ChatInput(BaseModel):
    message:str

class Params:
    pass

dataset = "InfoCable2"
#checkpoint_path = "./"+dataset+"_saved_model.pt"
checkpoint_path = "./InfoCable2_saved_model_160epochs_6layers_10cand_15_08.pt"



BASE_DIR = Path(__file__).resolve().parent
os.chdir(BASE_DIR / "explore")


checkpoint = torch.load(checkpoint_path)
params_dict = checkpoint['params']
qa_engine = QuestionEncoder()


from explore.load_data import DataLoader
from explore.models import Explore


params = Params()
for k, v in params_dict.items():
    setattr(params, k, v)

loader = DataLoader(dataset)
params.n_rel = loader.n_rel  

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

model = Explore(params, loader)
model.load_state_dict(checkpoint['state_dict'])
model = model.to(device)
model.eval()

app = FastAPI()


# Example api call:
# curl -X "POST" "10.10.184.217:13121/chat" -H "accept: application/json" -H "Content-Type: application/json" -d "{\"message\": \"An welches Patchpanel ist die Dose [VZSIRPJN] angeschlossen?\"}"
@app.post("/chat")
async def chat(message: ChatInput):
    # TODO
    # model.visual_path
    topic_entity_id, topic_entity_name = loader.get_topic_entity_id(message.message)
    print("Topic entity id:", topic_entity_id)
    print("Topic entity name reversed:", loader.id2entity[topic_entity_id])
    question_emb = qa_engine.encode(message.message)

    results = model.visual_path(
            subs=[np.array([topic_entity_id])],
            qids=None,
            objs=None,
            filepath=None,
            question_embedding=question_emb
        )
    print("Results:", results)
    
    answer, context_reference = main(ollama_model="gemma3:27b",results =results, topic_entity=topic_entity_name, question=message.message, top_k_candidates=8)


    
    return {
        "generated_answer": answer,
        "context": context_reference
    }

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8002)
