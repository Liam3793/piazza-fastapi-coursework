from datetime import datetime, timedelta, timezone

import pytest

from rules import most_active, post_status, reaction_transition
from security import hash_password, verify_password

NOON = datetime(2026, 12, 10, 12, 0, tzinfo=timezone.utc)
EXPIRY = NOON + timedelta(minutes=5)
ONE_SECOND = timedelta(seconds=1)
JUST_BEFORE_EXPIRY = EXPIRY - ONE_SECOND
JUST_AFTER_EXPIRY = EXPIRY + ONE_SECOND



def test_hash_password(user_logins):
    password = user_logins["Olga"]["password"]
    hashed = hash_password(password)
    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("wrong", hashed)


@pytest.mark.parametrize(
    "now, expected",
    [(JUST_BEFORE_EXPIRY, "Live"), (EXPIRY, "Expired"), (JUST_AFTER_EXPIRY, "Expired")],
    ids=["before", "at", "after"]
)
def test_post_status_boundary(now, expected):
    assert post_status(EXPIRY, now) == expected

# Mary's post with more likes than Nick's post ranks as most active
# compare posts swapped around so Mary's does not return most active in all scenarios
def test_higher_activity():
    mary_post = {"post_id": 3, "likes": 2, "dislikes": 1, "created_time": NOON}
    nick_post = {"post_id": 2, "likes": 1, "dislikes": 0, "created_time": NOON}

    assert most_active(mary_post, nick_post)
    assert not most_active(nick_post, mary_post)

# Most reactions trump most number of comments when comparing posts
def test_reactions_beat_comments_most_active():
        
        mary_post = {
            "post_id": 3, 
            "likes": 5, 
            "dislikes": 1, 
            "comments": [], 
            "created_time": NOON
        }

        nick_post = {
             "post_id": 2,
             "likes": 3,
             "dislikes": 2,
             "comments": ["Interesting post!", "I concur, it was informative.", "Thanks, that's constructive", "Nice way to put it"],
             "created_time": NOON
        }
        assert most_active(mary_post, nick_post)

# Both posts have same number of reactions, but newest post ranks as most active
def test_tie_newest_wins():
    olga_post = {"post_id": 7, "likes": 1, "dislikes": 0, "created_time": NOON}
    nick_post = {"post_id": 8, "likes": 0, "dislikes": 1, "created_time": NOON + timedelta(minutes=1)}

    assert most_active(nick_post, olga_post)
    assert not most_active(olga_post, nick_post)

# Both posts have same number reactions and creation time, lowest post_id ranks as most active
def test_tie_lowest_id_wins():
    olga_post = {"post_id": 1, "likes": 3, "dislikes": 7, "created_time": NOON}
    nick_post = {"post_id": 2, "likes": 8, "dislikes": 2, "created_time": NOON}

    assert most_active(olga_post, nick_post)
    assert not most_active(nick_post, olga_post)


# User's initial post reaction added
def test_initial_reaction():
    assert reaction_transition(None, "like") == "add"
    assert reaction_transition(None, "dislike") == "add"

# Repeated reaction kept, count stays at 1          
def test_repeated_reaction_no_increment():
    assert reaction_transition("like", "like") == "keep"
    assert reaction_transition("dislike", "dislike") == "keep"

# Switching reaction updates 
def test_update_switched_reaction():
    assert reaction_transition("like", "dislike") == "update"
    assert reaction_transition("dislike", "like") == "update"