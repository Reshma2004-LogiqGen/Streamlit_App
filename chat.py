import streamlit as st
from utils import build_prompt, embed_texts, cosine_similarity
from database import SessionLocal, db_save_chat
from groq import Groq
import os

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
client = Groq(api_key=GROQ_API_KEY)

def ask_groq_chat(messages, model="llama-3.3-70b-versatile", temperature=0.1):
    try:
        response = client.chat.completions.create(
            model=model, messages=messages, temperature=temperature
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Groq API error: {e}"

def chat_page():
    st.subheader("💬 Chat with your documents")
    user_question = st.text_input("Ask a question:", key="user_question")

    if st.button("Ask Question"):
        if not user_question.strip():
            st.warning("Type a question.")
        elif not st.session_state.get("embeddings"):
            st.warning("No processed documents.")
        else:
            retrieved = []
            q_emb = embed_texts([user_question])[0]

            sims = [
                (idx, cosine_similarity(q_emb, emb))
                for idx, emb in enumerate(st.session_state["embeddings"])
            ]
            sims.sort(key=lambda x: x[1], reverse=True)

            top_k = st.sidebar.slider(
                "Retrieve top K chunks", 1, 8, 4, key="chat_top_k"
            )
            top = sims[:top_k]

            for idx, score in top:
                meta = st.session_state["metadatas"][idx]
                retrieved.append({
                    "score": float(score),
                    "text": st.session_state["chunks"][idx],
                    "meta": meta
                })

            messages = build_prompt(
                user_question, retrieved, st.session_state.get("chat_history", [])
            )
            answer = ask_groq_chat(messages)

            upload_id = retrieved[0]["meta"].get("upload_id") if retrieved else None
            with SessionLocal() as db:
                db_save_chat(db, st.session_state.username, user_question, answer, upload_id)

            st.session_state.setdefault("chat_history", []).append(
                {"role": "user", "content": user_question}
            )
            st.session_state["chat_history"].append(
                {"role": "assistant", "content": answer}
            )

            st.markdown("*Answer:*")
            st.markdown(answer)

    # Conversation view
    st.markdown("---")
    st.markdown("*Conversation History*")
    for msg in st.session_state.get("chat_history", []):
        if msg["role"] == "user":
            st.markdown(f"🧑‍💻 *You:* {msg['content']}")
        else:
            st.markdown(f"🤖 *AI:* {msg['content']}")