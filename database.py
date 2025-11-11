# database.py
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, User, Upload, Chat

DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL, echo=False, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base.metadata.create_all(bind=engine)

# ----------------------
# CRUD helpers
# ----------------------
def db_register_user(db_session, username: str, password: str) -> bool:
    user = db_session.get(User, username)
    if user:
        return False
    db_session.add(User(username=username, password=password))
    db_session.commit()
    return True

def db_check_login(db_session, username: str, password: str) -> bool:
    user = db_session.get(User, username)
    return (user is not None) and (user.password == password)

def db_save_upload(db_session, username: str, filename: str, filepath: str) -> int:
    new_upload = Upload(username=username, filename=filename, filepath=filepath)
    db_session.add(new_upload)
    db_session.commit()
    db_session.refresh(new_upload)
    return new_upload.id

def db_save_chat(db_session, username: str, user_msg: str, bot_msg: str, upload_id=None):
    chat = Chat(username=username, upload_id=upload_id, user_message=user_msg, bot_message=bot_msg)
    db_session.add(chat)
    db_session.commit()