import os 

os.environ["JWT_SECRET"] = "test-only-secret-not-for-deployment-123456789"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from application import create_app
from database import get_db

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



# function to build arbitrary number of instances of Piazza application, 
# each test has its own instance has its own temp_path folder so data is contained in individual tests
# tests with multiple apps will sharing same database for tsting  data persistence when testing app restart 
@pytest.fixture 
def app_builder(tmp_path):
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
