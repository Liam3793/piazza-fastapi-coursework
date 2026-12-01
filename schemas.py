from pydantic import BaseModel, ConfigDict, Field, EmailStr, AwareDatetime, field_validator

from datetime import datetime, timedelta, timezone

from typing import Literal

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

# a post can only contain one or more of the four prescribed topics "Politics", "Health", "Sport", "Tech"
# brief requires a post timestamp to be rejected if does not have timezone - AwareDateTime enforces this
# brief only states blank, so min length 1 and max length kept as safety limit
class PostCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    body:str = Field(min_length=1, max_length=2000) 

    topics: list[Literal["Politics", "Health", "Sport", "Tech"]] = Field(min_length=1)

    expires_at: AwareDatetime

    @field_validator("title", "body")

    @classmethod
    def not_blank(cls, value):
        if value.strip() == "":
            raise ValueError("Must not be blank or contain WhiteSpace.")
        return value


# enforces no whitespace text in comments including blanks
# Max length to prevent comments becoming too long
class CommentCreate(BaseModel):
    body: str  = Field(min_length=2, max_length=500)

    @field_validator("body")
    @classmethod
    def not_blank(cls, value):
        if value.strip() == "":
            raise ValueError("Must not be blank or contain only whitespace.")
        return value

class CommentResponse(BaseModel):
    comment_id: int
    post_id : int
    author_id : int
    body: str
    comment_time : datetime
    model_config = ConfigDict(from_attributes=True)

class PostResponse(BaseModel):
    post_id: int
    author_id: int
    title: str
    body: str
    topics: list[str]
    created_time : datetime
    expires_at : datetime

    status: str
    likes: int
    dislikes: int
    comments: list[CommentResponse]



# TODO is reaction response needed? restrict quantity of Likes/Dislikes?

class ReactionCreate(BaseModel):
    value : Literal["like", "dislike"]

class ReactionResponse(BaseModel):
    post_id: int
    likes: int
    dislikes: int