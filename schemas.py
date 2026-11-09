from pydantic import BaseModel, ConfigDict, Field, EmailStr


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
    title: str
    body:str = Field(min_length=20, max_length=500) # TODO research standard appropriate post lengths
    post_id: int
    author_id: int



class PostResponse(BaseModel):
    topic: str
    title: str
    body: str
    model_config = ConfigDict(from_attributes=True)

class CommentCreate(BaseModel):
    body: str  = Field(min_length=2, max_length=200) # TODO research standard appropriate comment lengths

class CommentResponse(BaseModel):
    body: str
    comment_time = datetime
    model_config = ConfigDict(from_attributes=True)
    


# TODO is reaction response needed? restrict quantity of Likes/Dislikes?

class ReactionCreate(BaseModel):
    reaction_type: str ("like"/"dislike") # Research and enforce literals
    quantity: int
    reaction_time = Column(DateTime, nullable=False)

class ReactionResponse(BaseModel):
    user_id: int
    email_address: str
    reaction_time = Column(DateTime, nullable=False)
    model_config = ConfigDict(from_attributes=True)