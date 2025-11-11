# app.py
import streamlit as st
from dotenv import load_dotenv
import os
from auth import login_page, register_page
from upload import upload_page
from chat import chat_page


load_dotenv()

st.set_page_config(page_title="📚 RAG PDF Chatbot", page_icon="🤖", layout="wide")
for key in ["documents", "chunks", "metadatas", "embeddings", "chat_history"]:
    st.session_state.setdefault(key, [])
st.session_state.setdefault("logged_in", False)
st.session_state.setdefault("username", "")
st.session_state.setdefault("show_register", False)


# Page control
if not st.session_state.logged_in:
    if st.session_state.show_register:
        register_page()
    else:
        login_page()
    st.stop()

st.markdown(f"<h1 style='text-align:center'>📚 RAG PDF Chatbot — Welcome {st.session_state.username}</h1>", unsafe_allow_html=True)
if st.sidebar.button("Logout"):
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.show_register = False

upload_page()
chat_page()

st.sidebar.markdown("---")
st.sidebar.markdown("Made with ❤ by SK.RESHMA — Groq for chat, local embeddings, PostgreSQL for storage.")