import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from typing import List

model = SentenceTransformer("all-MiniLM-L6-v2")

def build_faiss_index(docs: List[str]):
    embeddings = model.encode(docs, batch_size=16, show_progress_bar=False)
    index = faiss.IndexFlatL2(embeddings.shape[1])
    index.add(np.array(embeddings).astype('float32'))
    return index, embeddings

def find_best_match(index, docs, question: str, top_k=3) -> List[str]:
    question_embedding = model.encode([question], show_progress_bar=False).astype('float32')
    distances, indices = index.search(question_embedding, k=top_k)
    top_matches = [docs[i] for i in indices[0] if i < len(docs)]
    # You can customize this ranking logic:
    top_matches_sorted = sorted(
        top_matches,
        key=lambda x: -len(set(x.lower().split()) & set(question.lower().split()))
    )
    return top_matches_sorted[:top_k]
