import streamlit as st
import os
from PyPDF2 import PdfReader
from database import SessionLocal, db_save_upload
from utils import chunk_text, embed_texts

UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", "uploads")

def upload_page():
    st.sidebar.header("Document Controls")

    uploaded_files = st.file_uploader(
        "Upload PDFs", type=["pdf"], accept_multiple_files=True
    )
    process_btn = st.sidebar.button("Process PDFs")
    top_k = st.sidebar.slider("Retrieve top K chunks", 1, 8, 4, key="upload_top_k")
    chunk_size = st.sidebar.number_input(
        "Chunk size", 300, 4000, 1000, 100, key="upload_chunk_size"
    )
    overlap = st.sidebar.number_input(
        "Chunk overlap", 0, 1000, 200, 50, key="upload_overlap"
    )

    # Clear session state
    if st.sidebar.button("Clear Data"):
        for k in ["documents", "chunks", "metadatas", "embeddings", "chat_history"]:
            st.session_state.pop(k, None)
        st.success("Cleared.")

    # Process uploaded PDFs
    if process_btn:
        if not uploaded_files:
            st.warning("Upload at least one PDF")
        else:
            st.info("Processing PDFs...")
            for up in uploaded_files:
                user_folder = os.path.join(UPLOAD_FOLDER, st.session_state.username)
                os.makedirs(user_folder, exist_ok=True)
                filepath = os.path.join(user_folder, up.name)
                with open(filepath, "wb") as f:
                    f.write(up.getbuffer())
                with SessionLocal() as db:
                    upload_id = db_save_upload(db, st.session_state.username, up.name, filepath)

                # Extract text
                reader = PdfReader(filepath)
                full_text = ""
                for i, page in enumerate(reader.pages):
                    page_text = page.extract_text() or ""
                    full_text += f"\n\n[[[PAGE {i+1}]]]\n" + page_text
                st.session_state.setdefault("documents", []).append({"filename": up.name, "text": full_text})

                # Chunk text
                pages = full_text.split("\n\n[[[PAGE ")
                for p in pages:
                    if p.strip():
                        if "]]]" in p:
                            try:
                                page_no_str, page_body = p.split("]]]", 1)
                                page_no = page_no_str.strip()
                                page_body = page_body.strip()
                            except:
                                page_no, page_body = "", p
                        else:
                            page_no, page_body = "", p
                        for c in chunk_text(page_body, int(chunk_size), int(overlap)):
                            if c.strip():
                                st.session_state.setdefault("chunks", []).append(c)
                                st.session_state.setdefault("metadatas", []).append({
                                    "source": up.name,
                                    "page": page_no,
                                    "upload_id": upload_id
                                })

            # Create embeddings
            st.success("PDFs processed. Creating embeddings...")
            embeddings_all = []
            for i in range(0, len(st.session_state.get("chunks", [])), 50):
                batch = st.session_state["chunks"][i:i+50]
                embs = embed_texts(batch)
                embeddings_all.extend(embs)
            st.session_state["embeddings"] = embeddings_all
            st.success("Embeddings created!")