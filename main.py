from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

import models
import schemas
from database import engine, get_db
from security import create_access_token, hash_password, verify_password, get_current_user

from datetime import datetime, timezone

from rules import post_status, most_active

from typing import Literal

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




# Each post shows its topics from prescribed topic list, status, comments, and likes/dislike counts

def build_post_response(post, db):
    topic_names = []
    for post_topic in post.topics:
        topic_names.append(post_topic.topic)

    reactions_for_post = db.query(models.Reaction).filter(models.Reaction.post_id == post.post_id).all()

    likes = 0
    dislikes = 0
    for reaction in reactions_for_post:
        if reaction.value == "like":
            likes += 1
        elif reaction.value == "dislike":
            dislikes += 1

    # Retrieves comments for post
    post_comments = db.query(models.Comment).filter(models.Comment.post_id == post.post_id).all()

    # arbitrary number of comments with their reapplied UTC timezone are added to post response.

    comment_list = []
    for comment in post_comments:
        comment_list.append(build_comment_response(comment))



    # Checks if a post is Live or Expired (both UTC with label removed so can be compared for expiry time)
    current_time = datetime.now(timezone.utc).replace(tzinfo=None)
    current_status = post_status(post.expires_at, current_time)

    # adds UTC label back as unable to be stored in SQLite
    created_time_utc = post.created_time.replace(tzinfo=timezone.utc)
    expires_at_utc = post.expires_at.replace(tzinfo=timezone.utc)

    post_response = {
        "post_id": post.post_id,
        "author_id": post.author_id,
        "title": post.title,
        "body": post.body,
        "topics": topic_names,
        "created_time": created_time_utc,
        "expires_at": expires_at_utc,
        "status": current_status,
        "likes": likes,
        "dislikes": dislikes,
        "comments": comment_list,
    }
    return post_response


# returns response for one comment, UTC timezone, which was dropped by SQLite (for database storage), is added back in comment_time
def build_comment_response(comment):
    comment_response = {
        "comment_id": comment.comment_id,
        "post_id" : comment.post_id,
        "author_id": comment.author_id,
        "body": comment.body,
        "comment_time": comment.comment_time.replace(tzinfo=timezone.utc),
    }
    return comment_response

# Expiring time must be later than post creation time
# Author of the post comes from the logged in user's token, not from the request body
@app.post("/posts", response_model=schemas.PostResponse, status_code=201)
def create_post(
    new_post_details: schemas.PostCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    current_time = datetime.now(timezone.utc)

    if new_post_details.expires_at <= current_time:
        raise HTTPException(status_code=422, detail="Expiry time must be later than the created time!")

    created_time_for_db = current_time.replace(tzinfo=None)
    expiry_in_utc = new_post_details.expires_at.astimezone(timezone.utc)
    expires_at_for_db = expiry_in_utc.replace(tzinfo=None)

    new_post = models.Post(
        author_id=current_user.user_id,
        title=new_post_details.title,
        body=new_post_details.body,
        created_time=created_time_for_db,
        expires_at=expires_at_for_db,
    )

    # method to filter repeated topics so same duplicate isn't saved twice
    unique_topics = []
    for topic in new_post_details.topics:
        if topic not in unique_topics:
            unique_topics.append(topic)

    # add one PostTopic row for each topic
    for topic in unique_topics:
        new_topic_row = models.PostTopic(topic=topic)
        new_post.topics.append(new_topic_row)

    db.add(new_post)
    db.commit()
    db.refresh(new_post)

    return build_post_response(new_post, db)


# Retrieve post by Primary Key, if the post does not exist returns 404
# Expired posts are still retrievable regardless of whether they are Live or expired
@app.get("/posts/{post_id}", response_model=schemas.PostResponse)
def get_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    post = db.query(models.Post).filter(models.Post.post_id == post_id).first()

    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")

    return build_post_response(post, db)

# works, add expiry check?

# returns a list of posts, filtered by topic chosen by the user and if Live or Expired
#  other entries will give 422 Unprocessable
@app.get("/posts", response_model=list[schemas.PostResponse])
def search_posts(
    topic: Literal["Politics", "Health", "Sport", "Tech"] | None = None,
    status: Literal["Live", "Expired"] | None = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):

    # retrieves all post rows from database only stored columns

    all_posts = db.query(models.Post).all()

    # post response is generated with all attributes incl topics Live/expired, likes, dislikes, comments
    # post in query is not kept unless filters for topic and statius are a match
    # empty list returned  if no post match filter; all posts returned if no filters given
    matching_posts = []
    for post in all_posts:

        post_response = build_post_response(post, db)

        keep_post = False

        topic_match = topic in post_response["topics"] or topic is None

        status_match = status is None or post_response["status"] == status

        if topic_match == True and status_match == True:
            keep_post = True
        

        if keep_post == True:
            matching_posts.append(post_response)

    return matching_posts
                

# set or replace the current user's reaction, returns the updated like/dislike counts
# checks happen in the brief's order: post exists or 404 if it doesn't, post is live or 409 if expired, users cannot like/dislike their own post (403 from brief)
@app.put("/posts/{post_id}/reaction", response_model=schemas.ReactionResponse)
def post_reactions(
    post_id: int,
    reaction_details: schemas.ReactionCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    # find the post and checks if exists, 404 if it doesn't
    post = db.query(models.Post).filter(models.Post.post_id == post_id).first()

    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")

    current_time = datetime.now(timezone.utc).replace(tzinfo=None)

    if post_status(post.expires_at, current_time) == "Expired":
        raise HTTPException(status_code=409, detail="Post has expired")

    if post.author_id == current_user.user_id:
        raise HTTPException(status_code=403, detail="You cannot react to your own post")

    existing_reaction = db.query(models.Reaction).filter(
        models.Reaction.post_id == post_id,
        models.Reaction.user_id == current_user.user_id,
    ).first()

    # after querying database checks to see if reaction is the first, if it is so add a new one to database
    # if a user changes their reaction, it changes the value but count does not get incremented.
    if existing_reaction is None:
        new_reaction = models.Reaction(
            post_id=post_id,
            user_id=current_user.user_id,
            value=reaction_details.value,
        )
        db.add(new_reaction)
    else:
        existing_reaction.value = reaction_details.value

    db.commit()

    # after checks are completed, post reactions are counted and added
    post_response = build_post_response(post, db)

    reaction_counts = {
        "post_id": post_id,
        "likes": post_response["likes"],
        "dislikes": post_response["dislikes"],
    }

    return reaction_counts

# add user comment to either their own or other users posts
# conditions check whether it exists and not expired or will return 404 Error and 409 Error respectively
@app.post("/posts/{post_id}/comments", response_model=schemas.CommentResponse, status_code=201)
def add_comment(
    post_id: int,
    comment_details: schemas.CommentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    # retrieves  the post, otherwise returns 404 error if post does not exist in database
    post = db.query(models.Post).filter(models.Post.post_id == post_id).first()

    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")

    # checks first if post is expired and will return 409 error
    current_time = datetime.now(timezone.utc).replace(tzinfo=None)

    if post_status(post.expires_at, current_time) == "Expired":
        raise HTTPException(status_code=409, detail="Post has expired")

    # comment stores its author (from the generated token for thre session), content and creation time
    new_comment = models.Comment(
        author_id=current_user.user_id,
        post_id=post_id,
        body=comment_details.body,
        comment_time=current_time,
    )

    db.add(new_comment)
    db.commit()
    db.refresh(new_comment)

    return build_comment_response(new_comment)


# most active and Live = most likes + most dislikes
# returns a list with either 1 or ZERO posts
@app.get("/topics/{topic}/most-active", response_model=list[schemas.PostResponse])
def most_active_post(
    topic: Literal["Politics", "Health", "Sport", "Tech"],
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    all_posts = db.query(models.Post).all()
    best_post = None

    for post in all_posts:
        post_response = build_post_response(post,db)

        topic_match = topic in post_response["topics"]
        is_live = post_response["status"] == "Live"

        if topic_match and is_live:
            if best_post is None:
                best_post = post_response
            elif most_active(post_response, best_post):
                best_post = post_response

    if best_post is None:
        return[]
    return [best_post]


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