from pydantic import BaseModel, ConfigDict, Field, EmailStr

from datetime import datetime, timedelta, timezone


class UserCreate(BaseModel):
    email: EmailStr
    password:str = Field(min_length=6) 

class UserResponse(BaseModel):
    user_id: int
    email: str
    model_config = ConfigDict(from_attributes=True)
    # DO NOT INCLUDE password or hashed password or secrets in UserResponse

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str

class PostCreate(BaseModel):
    topic: str
    title: str = Field(min_length=5, max_length=100)
    body:str = Field(min_length=20, max_length=2000) # TODO research standard appropriate post lengths
   

class PostResponse(BaseModel):
    post_id: int
    author_id: int
    topic: str
    title: str
    body: str
    model_config = ConfigDict(from_attributes=True)
    created_time : datetime
    expired_time : datetime

class CommentCreate(BaseModel):
    body: str  = Field(min_length=2, max_length=500) # TODO research standard appropriate comment lengths

class CommentResponse(BaseModel):
    comment_id: int
    post_id : int
    author_id : int
    body: str
    comment_time : datetime
    model_config = ConfigDict(from_attributes=True)
    


# TODO is reaction response needed? restrict quantity of Likes/Dislikes?

class ReactionCreate(BaseModel):
    reaction_type: str

class ReactionResponse(BaseModel):
    post_id: int
    likes: int
    dislikes: int