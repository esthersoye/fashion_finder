import pytest
from werkzeug.security import generate_password_hash, check_password_hash

NEW_USER = {
    "username": "Mary",
    "email": "mary@example.com",
    "password": "secretpassword",
    "confirm_password": "secretpassword",
}


def test_register_page_loads(client):
    response = client.get('/register')
    assert response.status_code == 200
    assert b"Create an account" in response.data


def test_register_success(client, mock_db):
    mock_db.fetchone.return_value = None

    response = client.post('/register', data=NEW_USER, follow_redirects=True)

    assert response.status_code == 200
    assert b"Account created. You can now log in." in response.data
    sql, params = mock_db.execute.call_args.args
    assert "INSERT INTO users" in sql
    username, email, password_hash = params
    assert username == "Mary"
    assert password_hash != "secretpassword"
    assert check_password_hash(password_hash, "secretpassword")


def test_register_duplicate_user(client, mock_db):
    mock_db.fetchone.return_value = (1,)

    response = client.post('/register', data=NEW_USER, follow_redirects=True)

    assert b"That username or email is already registered." in response.data


def test_register_password_mismatch(client):
    data = dict(NEW_USER, confirm_password="differentpassword")

    response = client.post('/register', data=data)

    assert b"Passwords must match." in response.data


def test_login_page_loads(client):
    response = client.get('/login')
    assert response.status_code == 200
    assert b"Log in" in response.data


def test_login_success(client, mock_db):
    hashed_pw = generate_password_hash("secretpassword")
    mock_db.fetchone.return_value = (1, "Mary", hashed_pw, False)

    response = client.post('/login', data={"username": "Mary", "password": "secretpassword"}, follow_redirects=True)

    assert response.status_code == 200
    assert b"Logged in successfully!" in response.data
    with client.session_transaction() as test_session:
        assert test_session["user_id"] == 1
        assert test_session["username"] == "Mary"


def test_login_invalid_password(client, mock_db):
    hashed_pw = generate_password_hash("secretpassword")
    mock_db.fetchone.return_value = (1, "Mary", hashed_pw, False)

    response = client.post('/login', data={"username": "Mary", "password": "wrongpassword"}, follow_redirects=True)

    assert response.status_code == 200
    assert b"Invalid username or password." in response.data
    with client.session_transaction() as test_session:
        assert "user_id" not in test_session


def test_login_unknown_user(client, mock_db):
    mock_db.fetchone.return_value = None

    response = client.post('/login', data={"username": "nouser", "password": "secretpassword"}, follow_redirects=True)

    assert response.status_code == 200
    assert b"Invalid username or password." in response.data


def test_logout(client):
    with client.session_transaction() as test_session:
        test_session["user_id"] = 1

    response = client.get('/logout', follow_redirects=True)

    assert response.status_code == 200
    assert b"You have been logged out." in response.data
    with client.session_transaction() as test_session:
        assert "user_id" not in test_session
