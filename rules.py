from datetime import datetime


# brief: a post is expired when current time >= expiry time
def post_status(expires_at: datetime, now: datetime) -> str:
    if now >= expires_at:
        return "Expired"
    return "Live"