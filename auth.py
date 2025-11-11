# auth.py
import streamlit as st
from database import SessionLocal, db_register_user, db_check_login

def login_page():
    st.title("🔐 Login")
    username = st.text_input("Username", key="login_username")
    password = st.text_input("Password", type="password", key="login_password")
    if st.button("Login"):
        with SessionLocal() as db:
            if db_check_login(db, username, password):
                st.session_state.logged_in = True
                st.session_state.username = username
                st.session_state.show_register = False
            else:
                st.error("Invalid credentials")
    st.markdown("Don't have an account? Register below.")
    if st.button("Go to Register"):
        st.session_state.show_register = True

def register_page():
    st.title("📝 Register")
    username = st.text_input("Create username", key="reg_username")
    password = st.text_input("Create password", type="password", key="reg_password")
    if st.button("Register"):
        with SessionLocal() as db:
            if not username.strip() or not password.strip():
                st.warning("Enter username and password")
            elif db_register_user(db, username, password):
                st.success("Registered — please login")
                st.session_state.show_register = False
            else:
                st.error("Username already exists")
    if st.button("Back to Login"):
        st.session_state.show_register = False