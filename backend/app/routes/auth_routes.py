from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app import models, schemas, utils
from app.database import get_db

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/signup", status_code=201)
def signup(payload: schemas.SignupIn, db: Session = Depends(get_db)):
    if not payload.email and not payload.phone:
        raise HTTPException(status_code=400, detail="Provide email or phone")
    if payload.email and db.query(models.User).filter(models.User.email == payload.email).first():
        raise HTTPException(status_code=409, detail="Email already registered")
    if payload.phone and db.query(models.User).filter(models.User.phone == payload.phone).first():
        raise HTTPException(status_code=409, detail="Phone already registered")
    
    user = models.User(
        name=payload.name,
        email=payload.email,
        phone=payload.phone,
        device_id=payload.device_id,
        country=payload.country,
        state=payload.state,
        city=payload.city,
        address=payload.address,
        password_hash=utils.hash_password(payload.password)
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"id": user.id, "name": user.name, "email": user.email, "phone": user.phone}

@router.post("/login")
def login(payload: schemas.LoginIn, db: Session = Depends(get_db)):
    if not payload.email and not payload.phone:
        raise HTTPException(status_code=400, detail="Provide email or phone")
    
    user = None
    if payload.email:
        user = db.query(models.User).filter(models.User.email == payload.email).first()
    elif payload.phone:
        user = db.query(models.User).filter(models.User.phone == payload.phone).first()
    
    if not user or not utils.verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = utils.create_access_token(subject=str(user.id))
    return {"access_token": token, "token_type": "bearer"}
