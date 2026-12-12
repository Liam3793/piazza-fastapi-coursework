from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from typing import Literal

import models
import schemas
from database import get_db
from security import get_current_user
from rules import post_status, most_active, reaction_transition

from clock_utils import standard_utc, get_now

router = APIRouter()


# Each post shows its topics from prescribed topic list, status, comments, and likes/dislike counts
def build_post_response(post, db, current_time):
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

    # aware timezones can be compareds
    # current_time = datetime.now(timezone.utc)

    # SQLite returns times without a timezone label, so label them as UTC when read
    created_time_utc= standard_utc(post.created_time)
    expires_at_utc = standard_utc(post.expires_at)


    # aware timezones can be compareds
    current_status = post_status(expires_at_utc, current_time)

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
        "comment_time": standard_utc(comment.comment_time),
    }
    return comment_response

# Expiring time must be later than post creation time
# Author of the post comes from the logged in user's token, not from the request body
@router.post("/posts", response_model=schemas.PostResponse, status_code=201)
def create_post(
    new_post_details: schemas.PostCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
    current_time: datetime = Depends(get_now),
):


    # current_time = datetime.now(timezone.utc)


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

    # return build_post_response(new_post, db)
    return build_post_response(new_post, db, current_time)


# Retrieve post by Primary Key, if the post does not exist returns 404
# Expired posts are still retrievable regardless of whether they are Live or expired
@router.get("/posts/{post_id}", response_model=schemas.PostResponse)
def get_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
    current_time: datetime = Depends(get_now),
):
    post = db.query(models.Post).filter(models.Post.post_id == post_id).first()

    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")

    # return build_post_response(post, db)
    return build_post_response(post, db, current_time)

# works, add expiry check?

# returns a list of posts, filtered by topic chosen by the user and if Live or Expired
#  other entries will give 422 Unprocessable
@router.get("/posts", response_model=list[schemas.PostResponse])
def search_posts(
    topic: Literal["Politics", "Health", "Sport", "Tech"] | None = None,
    status: Literal["Live", "Expired"] | None = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
    current_time: datetime = Depends(get_now),
):

    # retrieves all post rows from database only stored columns

    all_posts = db.query(models.Post).all()

    # post response is generated with all attributes incl topics Live/expired, likes, dislikes, comments
    # post in query is not kept unless filters for topic and statius are a match
    # empty list returned  if no post match filter; all posts returned if no filters given
    matching_posts = []
    for post in all_posts:

        # post_response = build_post_response(post, db)
        post_response = build_post_response(post, db, current_time)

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
@router.put("/posts/{post_id}/reaction", response_model=schemas.ReactionResponse)
def post_reactions(
    post_id: int,
    reaction_details: schemas.ReactionCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
    current_time: datetime = Depends(get_now),
):
    # find the post and checks if exists, 404 if it doesn't
    post = db.query(models.Post).filter(models.Post.post_id == post_id).first()

    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")

    # current_time = datetime.now(timezone.utc)

    if post_status(standard_utc(post.expires_at), current_time) == "Expired":
        raise HTTPException(status_code=409, detail="Post has expired")

    if post.author_id == current_user.user_id:
        raise HTTPException(status_code=403, detail="You cannot react to your own post")

    existing_reaction = db.query(models.Reaction).filter(
        models.Reaction.post_id == post_id,
        models.Reaction.user_id == current_user.user_id,
    ).first()

    # after querying database checks to see if reaction is the first, if it is so add a new one to database
    # if a user changes their reaction, it changes the value but count does not get incremented.
    
    # if existing_reaction is None:
    #     new_reaction = models.Reaction(
    #         post_id=post_id,
    #         user_id=current_user.user_id,
    #         value=reaction_details.value,
    #     )
    #     db.add(new_reaction)
    # else:
    #     existing_reaction.value = reaction_details.value

    if existing_reaction is None:
        existing_value = None
    else:
        existing_value = existing_reaction.value

    # enforces reaction rules: add initial reaction, keep a repeat, or update switched reaction
    new_value = reaction_details.value
    transition = reaction_transition(existing_value, new_value)

    if transition == "add":
        new_reaction = models.Reaction(
            post_id=post_id,
            user_id=current_user.user_id,
            value=new_value, 
        )
        db.add(new_reaction)
    elif transition == "update":
        existing_reaction.value = new_value


    db.commit()

    # after checks are completed, post reactions are counted and added
    # post_response = build_post_response(post, db)
    post_response = build_post_response(post, db, current_time)

    reaction_counts = {
        "post_id": post_id,
        "likes": post_response["likes"],
        "dislikes": post_response["dislikes"],
    }

    return reaction_counts

# add user comment to either their own or other users posts
# conditions check whether it exists and not expired or will return 404 Error and 409 Error respectively
@router.post("/posts/{post_id}/comments", response_model=schemas.CommentResponse, status_code=201)
def add_comment(
    post_id: int,
    comment_details: schemas.CommentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
    current_time: datetime = Depends(get_now)
):
    # retrieves  the post, otherwise returns 404 error if post does not exist in database
    post = db.query(models.Post).filter(models.Post.post_id == post_id).first()

    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")

    # checks first if post is expired and will return 409 error
    # current_time = datetime.now(timezone.utc)

    if post_status(standard_utc(post.expires_at), current_time) == "Expired":
        raise HTTPException(status_code=409, detail="Post has expired")

    # comment stores its author (from the generated token for thre session), content and creation time
    new_comment = models.Comment(
        author_id=current_user.user_id,
        post_id=post_id,
        body=comment_details.body,
        comment_time=current_time.replace(tzinfo=None),
    )

    db.add(new_comment)
    db.commit()
    db.refresh(new_comment)

    return build_comment_response(new_comment)


# most active and Live = most likes + most dislikes
# returns a list with either 1 or ZERO posts
@router.get("/topics/{topic}/most-active", response_model=list[schemas.PostResponse])
def most_active_post(
    topic: Literal["Politics", "Health", "Sport", "Tech"],
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
    current_time: datetime = Depends(get_now)
):
    all_posts = db.query(models.Post).all()
    best_post = None

    for post in all_posts:
        # post_response = build_post_response(post,db)
        post_response = build_post_response(post, db, current_time)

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