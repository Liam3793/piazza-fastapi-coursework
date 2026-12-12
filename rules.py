from datetime import datetime


# brief: a post is expired when current time >= expiry time
def post_status(expires_at: datetime, now: datetime) -> str:
    if now >= expires_at:
        return "Expired"
    return "Live"

# most active = highest total of likes + most dislikes, 
# if activity is tied, the newest post wins; if still tied, the lowest post_id wins
def most_active(post_a, post_b) -> bool:
    activity_a = post_a["likes"] + post_a["dislikes"]
    activity_b = post_b["likes"] + post_b["dislikes"]

    if activity_a != activity_b:
        return activity_a > activity_b

    if post_a["created_time"] != post_b["created_time"]:
        return post_a["created_time"] > post_b["created_time"]

    return post_a["post_id"] < post_b["post_id"]


# decides reaction rules: add user initial reaction, keep a repeated reaction value, or update a switched reaction 
def reaction_transition(existing_value, new_value):
    if existing_value is None:
        return "add"
    if existing_value == new_value:
        return "keep"
    else:
        return "update"