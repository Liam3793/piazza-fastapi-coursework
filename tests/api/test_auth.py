from datetime import datetime, timedelta, timezone

import jwt
import pytest

from security import ALGORITHM, SECRET_KEY


# TC01:
@pytest.mark.parametrize("name", ["Olga", "Nick", "Mary", "Nestor"])
def test_tc01_user_registers(client, user_logins, name):
    registered = client.post("/auth/register", json=user_logins[name])
    assert registered.status_code == 201
    body = registered.json()
    assert isinstance(body["user_id"], int)
    assert body == {"user_id": body["user_id"], "email": user_logins[name]["email"]}


# TC02: 
@pytest.mark.parametrize("name", ["Olga", "Nick", "Mary", "Nestor"])
def test_tc02_user_logs_in_and_receives_token(client, user_logins, name):
    client.post("/auth/register", json=user_logins[name])
    login_response = client.post("/auth/login", json=user_logins[name])
    assert login_response.status_code == 200
    assert login_response.json()["token_type"]=="bearer"
    token = login_response.json()["access_token"]
    payload=jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    assert payload["sub"] == user_logins[name]["email"]
    assert payload["exp"] > datetime.now(timezone.utc).timestamp()


# TC03
def test_tc03_request_without_token_rejected(client, users):
    response = client.get("/posts")
    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}
    

def test_health_ok_returns_200(client):
    response=client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_duplicate_registration(client, user_logins):
    registered = client.post("/auth/register", json=user_logins["Olga"])
    assert registered.status_code == 201
    duplicate = client.post("/auth/register", json=user_logins["Olga"])
    assert duplicate.status_code == 409
    assert duplicate.json() == {"detail": "Email already registered."}


def test_login_with_unknown_email(client, user_logins):
    login = client.post("/auth/login", json=user_logins["Olga"])
    assert login.status_code == 401
    assert login.json() == {"detail": "Invalid email or password"}


def test_valid_user_login_with_incorrect_password(client, user_logins):
    registered = client.post("/auth/register", json=user_logins["Olga"])
    assert registered.status_code == 201
    login = client.post("/auth/login", json={**user_logins["Olga"], "password": "incorrectpassword"})
    assert login.status_code == 401
    assert login.json() == {"detail": "Invalid email or password"}

def test_invalid_registration(client, user_logins):
    invalid_reg = client.post("/auth/register", json={**user_logins["Olga"], "email": "invalid"})
    assert invalid_reg.status_code == 422


@pytest.mark.parametrize("kind", ["missing", "invalid", "expired", "no-expiry", "unknown-user", "bad-signature"])
def test_reject_token(client, user_logins, kind):
    client.post("/auth/register", json=user_logins["Olga"])
    payload = {"sub": user_logins["Olga"]["email"], "exp": datetime.now(timezone.utc) + timedelta(minutes=10)}
    if kind == "expired":
        payload["exp"] = datetime(2000, 1, 1, tzinfo=timezone.utc)
    if kind == "no-expiry":
        del payload["exp"]
    if kind == "unknown-user":
        payload["sub"] = "unknown@example.com"
    key = "other-test-signing-key-12345678901234567890" if kind == "bad-signature" else SECRET_KEY
    token = "invalid" if kind == "invalid" else jwt.encode(payload, key, algorithm=ALGORITHM)
    headers = {} if kind == "missing" else {"Authorization": f"Bearer {token}"}
    response = client.get("/posts", headers=headers)
    assert response.status_code == 401