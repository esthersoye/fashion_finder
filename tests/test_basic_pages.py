import pytest


def test_index_page(client):
    response = client.get('/')
    assert response.status_code == 200
    assert b"Welcome to Fashion Finder" in response.data


def test_index_alias(client):
    response = client.get('/index')
    assert response.status_code == 200


def test_about_page(client):
    response = client.get('/about')
    assert response.status_code == 200
    assert b"About Us" in response.data


def test_page_not_found(client):
    response = client.get('/does-not-exist')
    assert response.status_code == 404
    assert b"Page not found" in response.data
