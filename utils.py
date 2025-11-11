# utils.py
from typing import List, Dict
import numpy as np
from sentence_transformers import SentenceTransformer

embed_model = SentenceTransformer("all-MiniLM-L6-v2")

def embed_texts(texts: List[str]) -> List[List[float]]:
    return embed_model.encode(texts).tolist()

def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
    if not text:
        return []
    chunks, start = [], 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end].strip())
        start += chunk_size - overlap
    return chunks

def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    if np.linalg.norm(a) == 0 or np.linalg.norm(b) == 0:
        return 0.0
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))

def build_prompt(question: str, retrieved: List[Dict], chat_history: List[Dict]) -> List[Dict]:
    system_msg = "You are an expert assistant. Answer using ONLY the provided document excerpts."
    context_texts = []
    for i, r in enumerate(retrieved):
        src = r["meta"].get("source", "unknown")
        page = r["meta"].get("page", "")
        header = f"Source {i+1} (file: {src} page:{page}):"
        context_texts.append(header + "\n" + r["text"])
    context_combined = "\n\n---\n\n".join(context_texts)
    user_intro = f"Here are the relevant document excerpts:\n\n{context_combined}\n\nQuestion: {question}"
    messages = [{"role": "system", "content": system_msg}]
    for m in chat_history[-6:]:
        messages.append({"role": m["role"], "content": m["content"]})
    messages.append({"role": "user", "content": user_intro})
    return messages