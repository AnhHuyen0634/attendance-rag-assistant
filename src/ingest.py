import os
import pickle
from dotenv import load_dotenv
import pdfplumber
import tiktoken
from openai import AzureOpenAI
import faiss
import numpy as np

load_dotenv()

client = AzureOpenAI(
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
)

EMBEDDING_DEPLOYMENT = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT")

DATA_DIR = "data"
INDEX_PATH = "data/faiss_index.bin"
CHUNKS_PATH = "data/chunks.pkl"

CHUNK_SIZE = 300
CHUNK_OVERLAP = 30


def extract_text_from_pdf(pdf_path: str) -> str:
    """PDFから全テキストを抽出"""
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages):
            page_text = page.extract_text() or ""
            text += f"\n[ページ {i+1}]\n" + page_text
    return text


def split_into_chunks(text: str, source: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[dict]:
    """トークン数ベースでテキストをチャンク分割、ソース情報も保持"""
    enc = tiktoken.get_encoding("cl100k_base")
    tokens = enc.encode(text)

    chunks = []
    start = 0
    while start < len(tokens):
        end = start + chunk_size
        chunk_tokens = tokens[start:end]
        chunk_text = enc.decode(chunk_tokens)
        chunks.append({
            "text": chunk_text,
            "source": source  # どのPDFか記録
        })
        start += chunk_size - overlap

    return chunks


def get_embedding(text: str) -> list[float]:
    """Azure OpenAIでEmbeddingを取得"""
    response = client.embeddings.create(
        input=[text],
        model=EMBEDDING_DEPLOYMENT,
    )
    return response.data[0].embedding


def build_index(chunks: list[dict]):
    """チャンクをEmbedding化してFAISSインデックスを構築"""
    embeddings = []
    for i, chunk in enumerate(chunks):
        print(f"Embedding中... {i+1}/{len(chunks)} [{chunk['source']}]")
        emb = get_embedding(chunk["text"])
        embeddings.append(emb)

    embeddings_np = np.array(embeddings, dtype="float32")
    dimension = embeddings_np.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(embeddings_np)

    return index


def main():
    # dataフォルダ内のPDFを全て取得
    pdf_files = [f for f in os.listdir(DATA_DIR) if f.endswith(".pdf")]
    
    if not pdf_files:
        print("PDFファイルが見つかりません。dataフォルダに入れてください。")
        return

    print(f"見つかったPDF: {pdf_files}")

    all_chunks = []
    for pdf_file in pdf_files:
        pdf_path = os.path.join(DATA_DIR, pdf_file)
        print(f"\n{pdf_file} からテキスト抽出中...")
        text = extract_text_from_pdf(pdf_path)

        print("チャンク分割中...")
        chunks = split_into_chunks(text, source=pdf_file)
        print(f"チャンク数: {len(chunks)}")
        all_chunks.extend(chunks)

    print(f"\n合計チャンク数: {len(all_chunks)}")
    print("FAISSインデックス構築中...")
    index = build_index(all_chunks)

    print("保存中...")
    faiss.write_index(index, INDEX_PATH)
    with open(CHUNKS_PATH, "wb") as f:
        pickle.dump(all_chunks, f)

    print("完了しました。")


if __name__ == "__main__":
    main()