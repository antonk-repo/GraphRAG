#import torch
#from sentence_transformers import SentenceTransformer


class AllMiniLM:
    def __init__(self):
        self.model = SentenceTransformer('all-MiniLM-L6-v2')

        self.emb_dim = 384
        self.name = "all-mini-lm"

    def embed(self, text):
        return torch.tensor(self.model.encode(text))
