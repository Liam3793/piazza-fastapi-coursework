from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

import models
import schemas 
from database import get_db
from security import create_access_token, hash_password, verify_password

router = APIRouter()

@router.post("/auth/register", response_model=schemas.UserResponse, status_code=201)
def register(new_user_details: schemas.UserCreate, db: Session = Depends(get_db)):
    email_already_used = db.query(models.User).filter(models.User.email == new_user_details.email).first()

    if email_already_used is not None:
        raise HTTPException(status_code=409, detail="Email already registered.")

    new_user = models.User(
        email=new_user_details.email,
        password_hash=hash_password(new_user_details.password),
    )

    db.add(new_user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Email already registered.")

    db.refresh(new_user)
    return new_user

@router.post("/auth/login", response_model=schemas.TokenResponse)
def login(user_login: schemas.UserLogin, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == user_login.email).first()

    if user is None:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    if not verify_password(user_login.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token({"sub": user.email})
    return {"access_token": token, "token_type": "bearer"}