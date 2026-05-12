import requests


class OllamaLLM:
    def __init__(self, ollama_url: str, model="gemma3:27b"):
        self.ollama_url = ollama_url
        self.model = model

    def chat(self, prompt):
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "temperature": 0
        }

        response = requests.post(self.ollama_url, json=payload)
        response.raise_for_status()

        return response.json()["response"]
