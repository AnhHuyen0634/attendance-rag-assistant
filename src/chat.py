import os
from dotenv import load_dotenv
from openai import AzureOpenAI
from search import search
import time

load_dotenv()

client = AzureOpenAI(
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
)

CHAT_DEPLOYMENT = os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT")

SYSTEM_PROMPT = """あなたは社内規約・マニュアルに関する質問に回答するアシスタントです。
以下のルールを厳守して回答してください。

【ルール】
1. 参考情報のみを根拠に回答する
2. 回答の各ポイントに必ず「（第◯条第◯項）」の形式で条文番号を明記する
3. 参考情報に記載がない場合は「規約には記載がありません」とだけ回答する
4. 推測や規約以外の一般知識で回答しない
5. 箇条書きで簡潔にまとめる
"""


def generate_answer(query: str, top_k: int = 2) -> dict:
    
    # 全体開始時間
    total_start = time.time()

    # ① Embedding + 検索の時間
    search_start = time.time()
    contexts = search(query, top_k=top_k)
    search_time = time.time() - search_start

    sources = list(set([c["source"] for c in contexts]))
    context_text = "\n\n---\n\n".join([c["text"] for c in contexts])

    user_prompt = f"""参考情報:
{context_text}

質問: {query}
"""

    # ② GPT回答生成の時間
    gpt_start = time.time()
    response = client.chat.completions.create(
        model=CHAT_DEPLOYMENT,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
    )
    gpt_time = time.time() - gpt_start

    total_time = time.time() - total_start

    answer = response.choices[0].message.content
    usage = response.usage

    return {
        "answer": answer,
        "sources": sources,
        "prompt_tokens": usage.prompt_tokens,
        "completion_tokens": usage.completion_tokens,
        "total_tokens": usage.total_tokens,
        "search_time": round(search_time, 2),  # 検索時間(秒)
        "gpt_time": round(gpt_time, 2),         # GPT生成時間(秒)
        "total_time": round(total_time, 2),      # 合計時間(秒)
    }


def generate_answer_stream(query: str, top_k: int = 2):
    """ストリーミングで回答生成"""
    total_start = time.time()  # 戻す
    
    search_start = time.time()
    contexts = search(query, top_k=top_k)
    search_time = time.time() - search_start

    sources = list(set([c["source"] for c in contexts]))
    context_text = "\n\n---\n\n".join([c["text"] for c in contexts])

    user_prompt = f"""参考情報:
{context_text}

質問: {query}
"""

    stream = client.chat.completions.create(
        model=CHAT_DEPLOYMENT,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        stream=True,
    )

    total_time = round(time.time() - total_start, 2)  # 戻す
    return stream, sources, round(search_time, 2), total_time  # total_timeも返す

if __name__ == "__main__":
    query = "入会の資格は？"
    result = generate_answer(query)
    print("質問:", query)
    print("回答:", result["answer"])
    print("参照元:", result["sources"])

