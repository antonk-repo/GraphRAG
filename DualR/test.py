from explore.models import Explore
print("explore import ok")

from sentence_transformers import SentenceTransformer
model = SentenceTransformer("BAAI/bge-m3")
print("encoder ok")