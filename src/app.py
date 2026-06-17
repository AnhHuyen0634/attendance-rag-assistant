import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

import streamlit as st
from chat import generate_answer, generate_answer_stream
import time

st.set_page_config(
    page_title="社内規約・マニュアル Q&Aアシスタント",
    page_icon="📄",
    layout="centered"
)

st.title("📄 社内規約・マニュアル Q&Aアシスタント")
st.caption("社内規約やマニュアルに関する質問を日本語で入力してください。")

# サイドバー: トークン使用量の累計
if "total_tokens_used" not in st.session_state:
    st.session_state.total_tokens_used = 0
if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("📊 トークン使用量")
    st.metric("累計トークン数", f"{st.session_state.total_tokens_used:,}")
    
    estimated_cost_usd = (st.session_state.total_tokens_used / 1000) * 0.002
    estimated_cost_jpy = estimated_cost_usd * 150
    st.metric("推定コスト", f"¥{estimated_cost_jpy:.4f}")
    
    st.divider()
    st.caption("💡 日本語は英語の約3倍トークンを消費します")
    
    if st.button("🗑️ 会話をリセット"):
        st.session_state.messages = []
        st.session_state.total_tokens_used = 0
        st.rerun()

    st.divider()
    st.header("💬 よくある質問")
    
    faqs = [
        "入会の資格は？",
        "退会の手続きは？",
        "拠出金はいくらですか？",
        "奨励金とは何ですか？",
        "持分の引出し方法は？",
        "配当金はどうなりますか？",
    ]
    
    for faq in faqs:
        if st.button(faq, key=f"faq_{faq}"):
            st.session_state.faq_selected = faq

# チャット履歴の表示
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if "tokens" in message:
           st.caption(f"🔢 入力:{message['tokens']['prompt']} / 出力:{message['tokens']['completion']} / 合計:{message['tokens']['total']} tokens")
if "faq_selected" in st.session_state and st.session_state.faq_selected:
    faq_prompt = st.session_state.faq_selected
    st.session_state.faq_selected = None

    st.session_state.messages.append({"role": "user", "content": faq_prompt})
    with st.chat_message("user"):
        st.markdown(faq_prompt)

    with st.chat_message("assistant"):
        with st.spinner("回答を生成中..."):
            result = generate_answer(faq_prompt)
        st.markdown(result["answer"])
        st.caption(f"🔢 入力:{result['prompt_tokens']} / 出力:{result['completion_tokens']} / 合計:{result['total_tokens']} tokens")
        st.caption(f"📄 参照元: {', '.join(result['sources'])}")

    st.session_state.total_tokens_used += result["total_tokens"]
    st.session_state.messages.append({
        "role": "assistant",
        "content": result["answer"],
        "tokens": {
            "prompt": result["prompt_tokens"],
            "completion": result["completion_tokens"],
            "total": result["total_tokens"],
        }
    })
    #
if prompt := st.chat_input("例: 入会の資格は？退会の手続きは？"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        stream, sources, search_time, total_time = generate_answer_stream(prompt)
        
        gpt_start = time.time()
        answer = st.write_stream(
            chunk.choices[0].delta.content
            for chunk in stream
            if chunk.choices and chunk.choices[0].delta.content
        )
        gpt_time = round(time.time() - gpt_start, 2)
        total_time = round(search_time + gpt_time, 2)

        # トークン数をtiktokenで計算
        import tiktoken
        enc = tiktoken.get_encoding("cl100k_base")
        completion_tokens = len(enc.encode(answer))
        
        st.caption(f"📄 参照元: {', '.join(sources)}")
        st.caption(f"⏱️ 検索:{search_time}秒 / GPT:{gpt_time}秒 / 合計:{total_time}秒")

    st.session_state.total_tokens_used += completion_tokens
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer,
    })