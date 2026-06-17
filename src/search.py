import os
import pickle
from dotenv import load_dotenv
from openai import AzureOpenAI
import faiss
import numpy as np
import streamlit as st

load_dotenv()

client = AzureOpenAI(
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
)

EMBEDDING_DEPLOYMENT = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT")

INDEX_PATH = "data/faiss_index.bin"
CHUNKS_PATH = "data/chunks.pkl"

@st.cache_resource
def load_index_and_chunks():
    index = faiss.read_index(INDEX_PATH)
    with open(CHUNKS_PATH, "rb") as f:
        chunks = pickle.load(f)
    return index, chunks


def get_embedding(text: str) -> list[float]:
    response = client.embeddings.create(
        input=[text],
        model=EMBEDDING_DEPLOYMENT,
    )
    return response.data[0].embedding


def search(query: str, top_k: int = 2) -> list[dict]:
    """質問に関連するチャンクをFAISSで検索"""
    index, chunks = load_index_and_chunks()

    query_embedding = get_embedding(query)
    query_vector = np.array([query_embedding], dtype="float32")

    distances, indices = index.search(query_vector, top_k)

    results = [chunks[i] for i in indices[0]]
    return results


if __name__ == "__main__":
    query = "入会の資格は？"
    results = search(query)
    for i, r in enumerate(results):
        print(f"--- 関連チャンク {i+1} [{r['source']}] ---")
        print(r["text"])
        print()
