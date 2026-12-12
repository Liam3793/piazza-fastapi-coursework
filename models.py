from sqlalchemy import Column, Integer, String, DateTime, UniqueConstraint, CheckConstraint, ForeignKey
from database import Base
from sqlalchemy.orm import relationship


class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)

class Post(Base):

    __tablename__ = "posts"

    post_id = Column(Integer, primary_key=True, index=True)
    author_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    title = Column(String, nullable=False)
    body = Column(String, nullable=False)
    created_time = Column(DateTime, nullable=False)
    expires_at = Column(DateTime, nullable=False)

    # relationship() adds topics to a new post, and fills in their post_id when the post is saved
    topics = relationship("PostTopic")


# a post can have many prescribed topics and a prescribed topic can have many posts
# post_id and topic together are the primary key so the same post_id topic pair cannot be saved twice
class PostTopic(Base):

    __tablename__ = "post_topics"

    post_id = Column(Integer, ForeignKey("posts.post_id"), primary_key=True)
    topic = Column(String, primary_key=True)

class Comment(Base):

    __tablename__ = "comments"

    comment_id = Column(Integer, primary_key=True)
    author_id = Column(Integer, ForeignKey("users.user_id"), nullable = False)
    post_id=Column(Integer, ForeignKey("posts.post_id"), nullable=False)
    body = Column(String, nullable=False)
    comment_time = Column(DateTime, nullable=False)



class Reaction(Base):

    __tablename__ = "reactions"
    __table_args__ = (
        UniqueConstraint("user_id", "post_id", name="unique_reaction"),
    )

    reaction_id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.user_id"),nullable=False)
    post_id=Column(Integer, ForeignKey("posts.post_id"), nullable=False)
    value = Column(String, nullable=False) # like or dislike
