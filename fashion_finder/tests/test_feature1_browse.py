import pytest
from decimal import Decimal

COLOURS = [(1, "Black"), (4, "Pink")]
CATEGORIES = [(3, "Dresses"), (1, "Tops")]
ITEMS = [
    (1, "Lace Trim Cami", Decimal("29.00"), "Urban Outfitters"),
    (9, "Satin Corset Top", Decimal("69.00"), "House of CB"),
]


def test_clothing_page(client, mock_db):
    #colours, categories, then items
    mock_db.fetchall.side_effect = [COLOURS, CATEGORIES, ITEMS]

    response = client.get('/clothing')

    assert response.status_code == 200
    assert b"Lace Trim Cami" in response.data
    assert b"Satin Corset Top" in response.data
    assert b"2 item(s) found" in response.data
    sql, params = mock_db.execute.call_args.args
    assert "WHERE" not in sql


def test_clothing_filter(client, mock_db):
    mock_db.fetchall.side_effect = [COLOURS, CATEGORIES, [ITEMS[1]]]

    response = client.get('/clothing?colour=4&category=1&max_price=70')

    assert response.status_code == 200
    assert b"Satin Corset Top" in response.data
    sql, params = mock_db.execute.call_args.args
    assert "i.ColourID = %s" in sql
    assert "i.CategoryID = %s" in sql
    assert "i.Price <= %s" in sql
    assert params == [4, 1, Decimal("70")]


def test_clothing_filter_no_results(client, mock_db):
    mock_db.fetchall.side_effect = [COLOURS, CATEGORIES, []]

    response = client.get('/clothing?max_price=1')

    assert b"No clothing items match your filters." in response.data


def test_clothing_filter_negative_price(client, mock_db):
    mock_db.fetchall.side_effect = [COLOURS, CATEGORIES, ITEMS]

    response = client.get('/clothing?max_price=-5')

    assert b"Price cannot be negative." in response.data
    sql, params = mock_db.execute.call_args.args
    assert "WHERE" not in sql


def test_item_details(client, mock_db):
    mock_db.fetchone.return_value = ("Satin Midi Dress", "Midi dress with a draped neckline",
                                     Decimal("119.00"), "House of CB", "Dresses", "M", "White")

    response = client.get('/item/10')

    assert response.status_code == 200
    assert b"Satin Midi Dress" in response.data
    assert b"House of CB" in response.data
    assert "€119.00".encode() in response.data


def test_item_details_not_found(client, mock_db):
    mock_db.fetchone.return_value = None

    response = client.get('/item/999')

    assert response.status_code == 404
