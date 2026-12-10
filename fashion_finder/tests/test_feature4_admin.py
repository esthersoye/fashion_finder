import pytest
from decimal import Decimal

BRANDS = [(3, "House of CB"), (1, "Urban Outfitters")]
CATEGORIES = [(3, "Dresses"), (1, "Tops")]
SIZES = [(2, "S"), (3, "M")]
COLOURS = [(1, "Black"), (4, "Pink")]
CHOICES = [BRANDS, CATEGORIES, SIZES, COLOURS]

NEW_ITEM = {
    "name": "Satin Slip Dress",
    "description": "Bias cut slip dress",
    "price": "85.00",
    "brand": "3",
    "category": "3",
    "size": "2",
    "colour": "4",
}


def login(client, is_admin=True):
    with client.session_transaction() as test_session:
        test_session["user_id"] = 1
        test_session["username"] = "admin"
        test_session["is_admin"] = is_admin


def test_admin_page_requires_admin(client):
    login(client, is_admin=False)
    response = client.get('/admin/items', follow_redirects=True)
    assert b"You must be logged in as an administrator" in response.data


def test_admin_items_page(client, mock_db):
    login(client)
    mock_db.fetchall.return_value = [(1, "Lace Trim Cami", "Urban Outfitters", Decimal("29.00"))]

    response = client.get('/admin/items')

    assert response.status_code == 200
    assert b"Lace Trim Cami" in response.data
    assert b"Add new item" in response.data


def test_add_item_page_loads(client, mock_db):
    login(client)
    mock_db.fetchall.side_effect = CHOICES

    response = client.get('/admin/items/add')

    assert response.status_code == 200
    assert b"House of CB" in response.data


def test_add_item(client, mock_db):
    login(client)
    mock_db.fetchall.side_effect = CHOICES + [[]]

    response = client.post('/admin/items/add', data=NEW_ITEM, follow_redirects=True)

    assert b"Satin Slip Dress was added." in response.data
    insert_sql, params = mock_db.execute.call_args_list[4].args
    assert "INSERT INTO clothing_item" in insert_sql
    assert params == ("Satin Slip Dress", "Bias cut slip dress", Decimal("85.00"), 3, 3, 2, 4)


def test_add_item_missing_name(client, mock_db):
    login(client)
    mock_db.fetchall.side_effect = CHOICES

    response = client.post('/admin/items/add', data=dict(NEW_ITEM, name=""))

    assert b"This field is required." in response.data


def test_edit_item_page_loads(client, mock_db):
    login(client)
    mock_db.fetchall.side_effect = CHOICES
    mock_db.fetchone.return_value = ("Satin Midi Dress", "Midi dress", Decimal("119.00"), 3, 3, 3, 1)

    response = client.get('/admin/items/10/edit')

    assert response.status_code == 200
    assert b'value="Satin Midi Dress"' in response.data


def test_edit_item(client, mock_db):
    login(client)
    mock_db.fetchall.side_effect = CHOICES + [[]]
    mock_db.fetchone.return_value = ("Old name", "", Decimal("1.00"), 3, 3, 3, 1)

    response = client.post('/admin/items/10/edit', data=NEW_ITEM, follow_redirects=True)

    assert b"Satin Slip Dress was updated." in response.data
    update_sql, params = mock_db.execute.call_args_list[5].args
    assert "UPDATE clothing_item" in update_sql
    assert params[-1] == 10


def test_edit_item_not_found(client, mock_db):
    login(client)
    mock_db.fetchall.side_effect = CHOICES
    mock_db.fetchone.return_value = None

    response = client.get('/admin/items/999/edit')

    assert response.status_code == 404


def test_delete_item(client, mock_db):
    login(client)
    mock_db.fetchall.return_value = []

    response = client.post('/admin/items/10/delete', follow_redirects=True)

    assert b"Item deleted." in response.data
    delete_sql, params = mock_db.execute.call_args_list[0].args
    assert "DELETE FROM clothing_item" in delete_sql
    assert params == (10,)


def test_delete_item_requires_admin(client, mock_db):
    login(client, is_admin=False)

    client.post('/admin/items/10/delete')

    mock_db.execute.assert_not_called()
