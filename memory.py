import os
import json
import requests
import numpy as np
from datetime import datetime
from typing import Union
from common import memory_file

HEADERS = {"Authorization": f"Bearer {os.getenv('OPENAI_API_KEY')}"}

memory_store = []

def load_memory():
    global memory_store
    try:
        if os.path.exists(memory_file):
            with open(memory_file, "r", encoding="utf-8") as f:
                memory_store = json.load(f)
    except Exception as e:
        print(f"load memory error: {e}")

load_memory()

def save_memory() -> str:
    try:
        with open(memory_file, "w", encoding="utf-8") as f:
            json.dump(memory_store, f, ensure_ascii=False, indent=2)
        return f"New memories saved - {memory_store[-1].get('text','')[:40]}..."
    except Exception as e:
        return f"error saving memory: {e}"

def get_embedding(text: str) -> Union[list, str]:
    try:
        url = "https://api.openai.com/v1/embeddings"
        data = {"model": "text-embedding-3-small", "input": text}
        response = requests.post(url, headers=HEADERS, json=data, timeout=20)

        if response.status_code != 200:
            return f"embedding error {response.status_code}: {response.text}"
        return response.json()["data"][0]["embedding"]
    except Exception as e:
        return f"embedding error: {e}"

def cosine_similarity(a: list, b: list) -> Union[float, None]:
    try:
        a, b = np.array(a), np.array(b)
        return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))
    except Exception as e:
        print(f"cosine similarity error: {e}")
        
    return None

def add_memory(text: str, threshold: float = 0.93) -> str:
    global memory_store
    try:
        new_embedding = get_embedding(text)
        if type(new_embedding) == str:
            return new_embedding

        for mem in memory_store:
            sim = cosine_similarity(mem.get("embedding"), new_embedding)
            if sim and sim > threshold:
                return "Similar memories already exist, skip saving."

        memory_store.append({
            "text": text,
            "embedding": new_embedding,
            "timestamp": datetime.now().isoformat(),
        })

        return save_memory()
    except Exception as e:
        return f"add memory error: {e}"

def retrieve_memory(query: str, top_k: int = 3, min_similarity: float = 0.5) -> Union[list, str]:
    try:
        if not memory_store:
            return "No memories have been stored yet."

        query_emb = get_embedding(query)
        if type(query_emb) == str:
            return query_emb

        scored = []
        for mem in memory_store:
            sim = cosine_similarity(mem.get("embedding"), query_emb)
            if sim and sim >= min_similarity:
                scored.append((mem["text"], sim))

        if not scored:
            return "No relevant memories were calculated."

        scored.sort(key=lambda x: x[1], reverse=True)
        results = [t for t, _ in scored[:top_k]]
        return results
    except Exception as e:
        return f"retrieve memory error: {e}"