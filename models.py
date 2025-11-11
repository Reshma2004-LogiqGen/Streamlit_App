# models.py
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime

Base = declarative_base()

class User(Base):
    _tablename_ = "users"
    username = Column(String(150), primary_key=True, index=True)
    password = Column(String(150), nullable=False)
    uploads = relationship("Upload", back_populates="user", cascade="all, delete-orphan")
    chats = relationship("Chat", back_populates="user", cascade="all, delete-orphan")

class Upload(Base):
    _tablename_ = "uploads"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(150), ForeignKey("users.username"), nullable=False)
    filename = Column(String(300), nullable=False)
    filepath = Column(Text, nullable=False)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    user = relationship("User", back_populates="uploads")
    chats = relationship("Chat", back_populates="upload")

class Chat(Base):
    _tablename_ = "chats"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(150), ForeignKey("users.username"), nullable=False)
    upload_id = Column(Integer, ForeignKey("uploads.id"), nullable=True)
    user_message = Column(Text, nullable=False)
    bot_message = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    user = relationship("User", back_populates="chats")
    upload = relationship("Upload", back_populates="chats")