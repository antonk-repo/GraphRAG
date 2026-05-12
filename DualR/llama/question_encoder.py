import torch
import numpy as np
from sentence_transformers import SentenceTransformer


class QuestionEncoder:
    def __init__(self, model_name="BAAI/bge-m3"):
        device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = SentenceTransformer(model_name, device=device)
        self.emb_dim = self.model.get_sentence_embedding_dimension()

    def encode(self, question_text: str) -> np.ndarray:
        emb = self.model.encode(
            [question_text],
            convert_to_tensor=True,
            normalize_embeddings=True
        )
        emb = emb.cpu().data.numpy()


        return emb