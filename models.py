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
    reaction_type = Column(String, nullable=False) # like or dislike

    # USER - regiustered accounts

# Unique email address and password (stored hash never plaintext)
# Expiring JWT Access Token
# DO NOT EXPOSE PSASSWORDS OT secrets in API responses

# USERS WILL HAVE THE BELOW

# Post
# Comment
# Reaction - ONLY ONE REACTION PER POST

# User Table will hve the below
 
# 	- Unique Identifier 
# 	- Password (stored and hashed)
# 	- Email (unique constraint candidate?)


# POSTS - posts created by valid users

# VALID TOPICS

#  - Politics
#  - Health
#  - Sport
#  - Tech

# POST MUST HAVE BELOW
#  - Unique identifier
#  - author (user id?)
#  - Title
#  - Message body
#  - comments (list/dictionary?)
#  - creation timestamp
#  - expiration timestamp
#  - Current Status (Live / Expired)
#  - Like/Dislike counts
#   - Associated comments

# NON WHITE SPACE TEXT

# AT LEAST ONE (count/ increment)




# COMMENTS - comments associated with posts

# MUSRT RECORD:
#  - author
#  - content
#  - creation timestamp


# Uses can add multiple comments






# REACTIONS - likes or dislikes associated with usewrs and posts


# One reaction per user per post
# Repeating same reaction on a post must not increase the count

# Switching from like to dislike (or vice versa) replaces previous reaction
# Authors cannot like or dislike their own posts


