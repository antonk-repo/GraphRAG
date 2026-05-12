from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

from CypherRAG.prompts import SYSTEM_INSTRUCTIONS, USER_INSTRUCTIONS


class CypherLLM:
    def __init__(self):
        model_id = "neo4j/text-to-cypher-Gemma-3-27B-Instruct-2025.04.0"

        self.tokenizer = AutoTokenizer.from_pretrained(model_id)
        self.model = AutoModelForCausalLM.from_pretrained(
            model_id,
            dtype=torch.bfloat16,
            device_map="auto"
        )

    def generate_cypher(self, schema: str, question: str) -> str:
        prompt = f"""{SYSTEM_INSTRUCTIONS}
        
{USER_INSTRUCTIONS.format(schema=schema, question=question)}"""

        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.model.device)
        outputs = self.model.generate(**inputs, max_new_tokens=256)
        result = outputs[0][inputs["input_ids"].shape[-1]:]
        return self.tokenizer.decode(result, skip_special_tokens=True)
