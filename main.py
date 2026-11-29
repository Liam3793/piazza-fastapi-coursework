from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

import models
import schemas
from database import engine, get_db
from security import create_access_token, hash_password, verify_password

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

@app.get("/health")
def health():
    return {
        "status": "ok",
    }

@app.post("/auth/register", response_model=schemas.UserResponse, status_code=201)
def register(new_user_details: schemas.UserCreate, db: Session = Depends(get_db)):
    email_already_used = db.query(models.User). filter(models.User.email == new_user_details.email).first()

    if email_already_used is not None:
        raise HTTPException(status_code=409, detail="Email already registered")

    new_user = models.User(
        email=new_user_details.email,
        password_hash=hash_password(new_user_details.password),
    )

    db.add(new_user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Email alredy registered")

    db.refresh(new_user)
    return new_user

@app.post("/auth/login", response_model=schemas.TokenResponse)
def login(user_login: schemas.UserLogin, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == user_login.email).first()

    if user is None:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    if not verify_password(user_login.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token({"sub": user.email})
    return {"access_token": token, "token_type": "bearer"}

# Method	Endpoint	Purpose	Successful response
# POST	/auth/register	Register a user	201, public user details
# POST	/auth/login	Authenticate a user	200, access token and token type
# POST	/posts	Create a post	201, created post
# GET	/posts	Browse posts; optional topic and status filters	200, list of posts
# GET	/posts/{post_id}	Retrieve one post	200, post details
# PUT	/posts/{post_id}/reaction	Set or replace the current user’s reaction	200, updated reaction counts
# POST	/posts/{post_id}/comments	Add a comment	201, created comment
# GET	/topics/{topic}/most-active	Retrieve the most-active live post	200, a list containing zero or one post
# GET	/health	Check application health	200, health status

# GET REQUESTS = 404 NOT FOUND ERROR - HTTPException

# pydantic va;idation - dont include ="None" for values in json payload - can trigger error 
# if required format not given

# response model; - can include schemas/models 

# synchonous vs asynchronous - clock drift? slide 9 week