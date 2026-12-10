import pytest
from decimal import Decimal


def login(client):
    with client.session_transaction() as test_session:
        test_session["user_id"] = 1
        test_session["username"] = "Jane"
        test_session["is_admin"] = False


def test_wishlist_requires_login(client):
    response = client.get('/wishlist', follow_redirects=True)
    assert b"Please log in to view this page." in response.data


def test_wishlist_page(client, mock_db):
    login(client)
    mock_db.fetchall.return_value = [(10, "Satin Midi Dress", Decimal("119.00"), "House of CB")]

    response = client.get('/wishlist')

    assert response.status_code == 200
    assert b"Satin Midi Dress" in response.data
    sql, params = mock_db.execute.call_args.args
    assert params == (1,)


def test_wishlist_empty(client, mock_db):
    login(client)
    mock_db.fetchall.return_value = []

    response = client.get('/wishlist')

    assert b"Your wishlist is empty." in response.data


def test_add_to_wishlist(client, mock_db):
    login(client)
    mock_db.fetchone.return_value = ("Satin Midi Dress", "Midi dress", Decimal("119.00"),
                                     "House of CB", "Dresses", "M", "White")

    response = client.post('/wishlist/add/10', follow_redirects=True)

    assert b"Item saved to your wishlist." in response.data
    insert_sql, params = mock_db.execute.call_args_list[0].args
    assert "INSERT INTO wishlist" in insert_sql
    assert params == (1, 10)


def test_add_to_wishlist_requires_login(client):
    response = client.post('/wishlist/add/10', follow_redirects=True)
    assert b"Please log in to view this page." in response.data


def test_remove_from_wishlist(client, mock_db):
    login(client)
    mock_db.fetchall.return_value = []

    response = client.post('/wishlist/remove/10', follow_redirects=True)

    assert b"Item removed from your wishlist." in response.data
    delete_sql, params = mock_db.execute.call_args_list[0].args
    assert "DELETE FROM wishlist" in delete_sql
    assert params == (1, 10)


def test_item_details_save_button(client, mock_db):
    login(client)
    mock_db.fetchone.return_value = ("Satin Midi Dress", "Midi dress", Decimal("119.00"),
                                     "House of CB", "Dresses", "M", "White")

    response = client.get('/item/10')

    assert b"Save to wishlist" in response.data
