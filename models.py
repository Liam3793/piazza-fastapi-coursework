from sqlalchemy import Column, Integer, String, DateTime, UniqueConstraint
from database import Base


class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, index=True)
    email_address = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)

class Post(Base):

    # TODO: implement Foreign Key to reference "user_id" in User
    # Research SQLAlchemy Foreign Keys linking users' reactions to posts


    __tablename__ = "posts"
    post_id = Column(Integer, primary_key=True, index=True)
    author_id = Column(Integer, unique=False, nullable=False)
    topic = Column(String, nullable=False)
    title = Column(String, nullable=False)
    body = Column(String, nullable=False)
    created_time = Column(DateTime, nullable=False)
    expired_time = Column(DateTime, nullable=False)

class Comment(Base):

    # TODO: implement Foreign Key to reference "user_id" in User
    # Research SQLAlchemy Foreign Keys linking users' reactions to posts



# TODO: one reaction per user per post = combination key of ID of the post and ID of the user
# enforce with a Unique Constraint for the ID of the post and the ID of the user
# Research SQLAlchemy Foreign Keys linking users' reactions to posts

    __tablename__ = "comments"

    post_id=Column(Integer, unique=False, nullable=False)
    comment_id = Column(Integer, primary_key=True)
    author_id = Column(Integer, unique=False, nullable = False)
    body = Column(String, nullable=False)
    comment_time = Column(DateTime, nullable=False)



class Reaction(Base):

    __tablename__ = "reactions"
    __table_args__ = (
        UniqueConstraint("user_id", "post_id", name="unique_reaction"),
    )

    reaction_id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)
    post_id=Column(Integer, nullable=False)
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


