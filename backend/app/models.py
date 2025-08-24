from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(255), nullable=True, unique=True, index=True)
    phone = Column(String(32), nullable=True, unique=True, index=True)
    device_id = Column(String(255), nullable=True)
    country = Column(String(80), nullable=True)
    state = Column(String(80), nullable=True)
    city = Column(String(80), nullable=True)
    address = Column(String(255), nullable=True)
    password_hash = Column(String(255), nullable=False)

    videos = relationship("Video", back_populates="user", cascade="all,delete")


class Video(Base):
    __tablename__ = "videos"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    video_filename = Column(String(255), nullable=False)
    upload_time = Column(DateTime, default=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="videos")
