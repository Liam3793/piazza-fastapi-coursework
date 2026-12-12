import pytest

# @pytest.mark.parametrize("name", ["Olga", "Nick", "Mary"], ids=["tc04_olga", "tc05_nick", "tc06_mary"])
# def test_tc04_to_tc06_user_creates_tech_post(client, users, tech_post_details, name):
#     created = client.post("/posts", json=tech_post_details, headers=users[name]["headers"])
#     assert created.status_code == 201
#     body = created.json()
#     assert body["author_id"] == users[name]["user_id"]
#     assert body["topics"] == ["Tech"]
#     assert body["expires_at"] == tech_post_details["expires_at"]

# TC04
def test_tc04_olga_creates_tech_post_with_expiry(client, users, tech_post_details):
    created = client.post("/posts", json=tech_post_details, headers=users["Olga"]["headers"])
    assert created.status_code == 201
    body = created.json()
    assert body["author_id"] == users["Olga"]["user_id"]
    assert body["topics"] == ["Tech"]
    assert body["expires_at"] == tech_post_details["expires_at"]


# TC05 TC06
@pytest.mark.parametrize("name", ["Nick", "Mary"], ids=["tc05_nick", "tc06_mary"])
def test_tc05_tc06_user_creates_tech_post(client, users, tech_post_details, name):
    created = client.post("/posts", json=tech_post_details, headers=users[name]["headers"])
    assert created.status_code == 201
    body = created.json()
    assert body["author_id"] == users[name]["user_id"]
    assert body["topics"] == ["Tech"]


# TC07
def test_tc07_three_tech_posts(client, users, tech_posts):
    browsed = client.get("/posts", params={"topic": "Tech"}, headers=users["Olga"]["headers"])
    assert browsed.status_code == 200
    posts = browsed.json()
    assert len(posts) == 3
    assert posts == [tech_posts["Olga"], tech_posts["Nick"], tech_posts["Mary"]]
    for post in posts:
        assert post["likes"] == 0
        assert post["dislikes"] == 0
        assert post["comments"] == []


# TC08
def test_tc08_likes_on_marys_post(client, users, tech_posts):
    mary_post_id = tech_posts["Mary"]["post_id"]

    nick_like_mary = client.put(f"/posts/{mary_post_id}/reaction", json={"value": "like"}, headers=users["Nick"]["headers"])
    assert nick_like_mary.status_code == 200
    assert nick_like_mary.json()["likes"] == 1

    olga_like_mary = client.put(f"/posts/{mary_post_id}/reaction", json={"value": "like"}, headers=users["Olga"]["headers"])
    assert olga_like_mary.status_code == 200
    assert olga_like_mary.json()["likes"] == 2

# TC09
def test_tc09_nestor_like_and_dislike(client, users, tech_posts):
    nick_post_id = tech_posts["Nick"]["post_id"]
    mary_post_id = tech_posts["Mary"]["post_id"]

    nestor_like_nick = client.put(f"/posts/{nick_post_id}/reaction", json={"value": "like"}, headers=users["Nestor"]["headers"])
    assert nestor_like_nick.status_code == 200
    assert nestor_like_nick.json()["likes"] == 1

    nestor_dislike_mary = client.put(f"/posts/{mary_post_id}/reaction", json={"value": "dislike"}, headers=users["Nestor"]["headers"])
    assert nestor_dislike_mary.status_code == 200
    assert nestor_dislike_mary.json()["dislikes"] == 1

# TC10
def test_tc10_reaction_counts(client, users, reactions):
    mary_post = client.get(f"/posts/{reactions['Mary']['post_id']}", headers=users["Olga"]["headers"])
    assert mary_post.status_code == 200
    assert mary_post.json()["likes"] == 2
    assert mary_post.json()["dislikes"] == 1

    nick_post = client.get(f"/posts/{reactions['Nick']['post_id']}", headers=users["Olga"]["headers"])
    assert nick_post.status_code == 200
    assert nick_post.json()["likes"] == 1

# TC11
def test_tc11_mary_cannot_like_own_post(client, users, tech_posts):
    mary_post_id = tech_posts["Mary"]["post_id"]
    mary_like_own = client.put(f"/posts/{mary_post_id}/reaction", json={"value": "like"}, headers=users["Mary"]["headers"])
    assert mary_like_own.status_code == 403
    assert mary_like_own.json() == {"detail": "You cannot react to your own post"}

# TC12
@pytest.mark.parametrize("user", ["Nick", "Olga"], ids=["tc12_nick", "tc12_olga"])
def test_tc12_comments_mary_post(client, users, tech_posts, comment_details, user):
    mary_post_id = tech_posts["Mary"]["post_id"]
    for body in comment_details[user]:
        comment = client.post(f"/posts/{mary_post_id}/comments", json={"body": body}, headers=users[user]["headers"])
        assert comment.status_code == 201
        assert comment.json()["author_id"] == users[user]["user_id"]


# TC13
def test_tc13_browsing_counts_comments(client, users, comments):
    mary_post_id = comments["Mary"]["post_id"]
    nick_post_id = comments["Nick"]["post_id"]
    tech_response = client.get("/posts", params={"topic": "Tech"}, headers=users["Olga"]["headers"])
    assert tech_response.status_code == 200
    for post in tech_response.json():
        if post["post_id"] == mary_post_id:
            mary_post = post
        elif post["post_id"] == nick_post_id:
            nick_post = post
    assert mary_post["likes"] == 2
    assert mary_post["dislikes"] == 1
    assert len(mary_post["comments"]) == 4
    assert nick_post["likes"] == 1

# TC14
def test_tc14_nestor_health(client, users, health_post_detail):
    created = client.post("/posts", json=health_post_detail, headers=users["Nestor"]["headers"])
    assert created.status_code == 201
    body = created.json()
    assert body["author_id"] == users["Nestor"]["user_id"]
    assert body["topics"] == ["Health"]

# TC15
def test_tc15_health_return_health(client, users, health_post):
    health_response = client.get("/posts", params={"topic": "Health"}, headers=users["Mary"]["headers"])
    assert health_response.status_code == 200
    assert health_response.json() == [health_post]

# TC16
def test_tc16_mary_comment_nestor(client, users, health_post):
    comment = client.post(f"/posts/{health_post['post_id']}/comments", json={"body": "Acai Bowl!"}, headers=users["Mary"]["headers"])
    assert comment.status_code == 201
    assert comment.json()["author_id"] == users["Mary"]["user_id"]


# TC17  - 5 minutes after Nestor's Health post expires

def test_tc17_mary_react_expired_post(client, users, health_post, clock):
    clock.advance(minutes=10)
    mary_dislike = client.put(f"/posts/{health_post['post_id']}/reaction", json={"value": "dislike"}, headers=users["Mary"]["headers"])
    assert mary_dislike.status_code == 409
    assert mary_dislike.json() == {"detail": "Post has expired"}


# TC18 - 5 minutes after Nestor's Health post expires
def test_tc_18_readable_expired(client, users, health_comment, clock):
    clock.advance(minutes=10)
    health_response = client.get(f"/posts/{health_comment['post_id']}", headers=users["Nestor"]["headers"])
    assert health_response.status_code == 200
    expired_post = health_response.json()
    assert expired_post["status"] == "Expired"
    assert len(expired_post["comments"]) == 1
    assert expired_post["comments"][0]["author_id"] == users["Mary"]["user_id"]

# TC19
def test_tc19_no_expired_sport(client, users):
    sport_response = client.get("/posts", params={"topic": "Sport", "status": "Expired"}, headers=users["Nick"]["headers"])
    assert sport_response.status_code == 200
    assert sport_response.json() == []

# TC20
# def test_tc20_mary_most_active(client, users, reactions):
#     most_active = client.get("/topics/Tech/most-active", headers=users["Nestor"]["headers"])
#     assert most_active.status_code == 200
#     assert len(most_active.json()) == 1
#     assert most_active.json()[0]["post_id"] == reactions["Mary"]["post_id"]

def test_tc20_mary_most_active(client, users, reactions, health_post, clock):
    clock.advance(minutes=10)
    most_active = client.get("/topics/Tech/most-active", headers=users["Nestor"]["headers"])
    assert most_active.status_code == 200
    assert len(most_active.json()) == 1
    assert most_active.json()[0]["post_id"] == reactions["Mary"]["post_id"]
