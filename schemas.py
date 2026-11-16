from pydantic import BaseModel, ConfigDict, Field, EmailStr

from datetime import datetime, timedelta, timezone


class UserCreate(BaseModel):
    email_address: EmailStr
    password:str = Field(min_length=6, max_length=20) # TODO research standard password lengths

class UserResponse(BaseModel):
    user_id: int
    email_address: str
    model_config = ConfigDict(from_attributes=True)
    # DO NOT INCLUDE password or hashed password or secrets in UserResponse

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
    user_id: int
    email_address: str
    reaction_time = Column(DateTime, nullable=False)
    model_config = ConfigDict(from_attributes=True)