from security import hash_password, verify_password


# -----------------------------
#     Password Hashing Tests
# -----------------------------


def test_hash_password(user_logins):
    password = user_logins["Olga"]["password"]
    hashed = hash_password(password)
    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("wrong", hashed)