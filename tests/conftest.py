import pytest
from unittest.mock import MagicMock
from fashion_finder import app as flask_app


@pytest.fixture
#CSRF off so the tests can post forms
def app():
    flask_app.config.update({"TESTING": True, "WTF_CSRF_ENABLED": False, "SECRET_KEY": "test_secret_key"})
    yield flask_app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def mock_db(monkeypatch):
    #fake connection so the tests don't need a real database
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_conn.cursor.return_value = mock_cursor

    monkeypatch.setattr("app.routes.db_connect", lambda: mock_conn)
    return mock_cursor
