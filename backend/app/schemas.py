from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class SignupIn(BaseModel):
    name: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    device_id: Optional[str] = None
    country: Optional[str] = None
    state: Optional[str] = None
    city: Optional[str] = None
    address: Optional[str] = None
    password: str

class LoginIn(BaseModel):
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    password: str

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"

class VideoOut(BaseModel):
    id: int
    video_filename: str
    upload_time: datetime
    class Config:
        orm_mode = True
