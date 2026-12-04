import torch
from transformers import AutoTokenizer, AutoModel


class BGEm3:
    def __init__(self):
        model_name = 'BAAI/bge-m3'
        self.tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True, torch_dtype=torch.bfloat16)
        self.tokenizer.pad_token = self.tokenizer.eos_token
        self.model = AutoModel.from_pretrained(model_name, trust_remote_code=True)

        self.emb_dim = 1024
        self.name = "bge-m3"

    def embed(self, text):
        batch_dict = self.tokenizer(text, max_length=8192, padding=True, truncation=True, return_tensors='pt')
        outputs = self.model(**batch_dict).last_hidden_state

        return outputs[:, 0]
