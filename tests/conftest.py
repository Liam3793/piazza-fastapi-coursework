import os 

os.environ["JWT_SECRET"] = "test-only-secret-not-for-deployment-123456789"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timedelta, timezone

from application import create_app
from database import get_db
from clock_utils import get_now

USERS = {
    "Olga":   
        {"email": "olga@example.com",   
         "password": "olgasecret123"},

    "Nick":   
        {"email": "nick@example.com",   
         "password": "nicksecret123"},

    "Mary":   
        {"email": "mary@example.com",   
         "password": "marysecret123"},

    "Nestor": 
        {"email": "nestor@example.com", 
         "password": "nestorsecret123"},
}

# Fake Clock replaces time from real clock for purposes of tests
class FakeClock:
    def __init__(self, start_time):
        self.now = start_time

    def get_now(self):
        return self.now

    def advance(self, **time_to_add):
        self.now += timedelta(**time_to_add)


@pytest.fixture
def clock():
    return FakeClock(datetime(2026, 12, 10, 12, 0, tzinfo=timezone.utc))

# function to build arbitrary number of instances of Piazza application, 
# each test has its own instance, temp_path folder so data is contained in individual tests
# tests with multiple apps will sharing same database for testing  data persistence when testing app restart 
@pytest.fixture 
def app_builder(tmp_path, clock):
    engine = create_engine(
        f"sqlite:///{tmp_path / 'test.db'}",
        connect_args={"check_same_thread": False}
    )
    sessions = sessionmaker(bind=engine)
    apps=[]

    def build_app():
        app = create_app(engine)

        def override_db():
            with sessions() as session:
                yield session

        app.dependency_overrides[get_db] = override_db
        app.dependency_overrides[get_now] = clock.get_now
        apps.append(app)
        return app

    yield build_app

    for app in apps:
        app.dependency_overrides.clear()
    engine.dispose()


@pytest.fixture
def client(app_builder):
    with TestClient(app_builder()) as test_client:
        yield test_client

@pytest.fixture
def user_logins():
    return USERS

@pytest.fixture
def users(client):
    registered_users = {}
    for name, login_details in USERS.items():
        registration = client.post("/auth/register", json=login_details)
        assert registration.status_code == 201

        login = client.post("/auth/login", json=login_details)
        assert login.status_code == 200
        token = login.json()["access_token"]

        registered_users[name] = {
            "user_id" : registration.json()["user_id"],
            "email": login_details["email"],
            "token":token,
            "headers": {"Authorization": f"Bearer {token}"}
        }

    return registered_users

@pytest.fixture
def tech_post_details():
    return {"title": "Kubernetes and SQLite", "body": "Is one replica enough when using SQLite?", "topics": ["Tech"], "expires_at": "2031-01-01T09:00:00Z"}


@pytest.fixture
def tech_posts(client, users, tech_post_details):
    created_posts = {}
    for name in ["Olga", "Nick", "Mary"]:
        created = client.post("/posts", json=tech_post_details, headers=users[name]["headers"])
        assert created.status_code == 201
        created_posts[name] = created.json()
    return created_posts

@pytest.fixture
def reactions(client, users, tech_posts):
    test_reactions = [("Nick", "Mary", "like"), ("Olga", "Mary", "like"), ("Nestor", "Nick", "like"), ("Nestor", "Mary", "dislike")]
    for user, author, reaction in test_reactions:
        post_id = tech_posts[author]["post_id"]
        reacted = client.put(f"/posts/{post_id}/reaction", json={"value": reaction}, headers=users[user]["headers"])
        assert reacted.status_code == 200
    return tech_posts

@pytest.fixture
def comment_details():
    return{
        "Nick" : ["Good post!", "Thanks for sharing."],
        "Olga" : ["I agree.", "Very Interesting."],
    }

@pytest.fixture 
def comments(client, users, reactions, comment_details):
    mary_post_id = reactions["Mary"]["post_id"]
    for commenter, bodies in comment_details.items():
        for body in bodies:
            comment = client.post(f"/posts/{mary_post_id}/comments", json={"body": body}, headers=users[commenter]["headers"])
            assert comment.status_code == 201
    return reactions

@pytest.fixture
def health_post_detail():
    return {"title": "Healthy start to the day", "body": "What is your healthy breakfast idea?", "topics": ["Health"], "expires_at": "2026-12-10T12:05:00Z"}

@pytest.fixture
def health_post(client, users, tech_posts, health_post_detail):
    created = client.post("/posts", json=health_post_detail, headers=users["Nestor"]["headers"])
    assert created.status_code == 201
    return created.json()

@pytest.fixture
def health_comment(client, users, health_post):
    comment = client.post(f"/posts/{health_post['post_id']}/comments", json={"body": "Acai Bowl!"}, headers=users["Mary"]["headers"])
    assert comment.status_code == 201
    return health_post