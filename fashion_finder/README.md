# Fashion Finder

A Flask web app for browsing clothing from different brands in one place.
Built by Esther Aribasoye (R00247121) for INFO8021 DevOps Strategy and Automation, MTU.

## Who it's for

Students and young shoppers (roughly 18 to 30) who shop at trendy and
streetwear brands like Urban Outfitters, House of CB and Oh Polly, and
want to compare items and stay within a budget.

## Features

- **Home and About Us** – basic pages
- **Browse and filter** – view all clothing, filter by colour, category and maximum price, and view item details
- **User accounts** – register, log in and log out (passwords are hashed)
- **Wishlist** – logged-in users can save and remove items
- **Manage clothing** – the admin can add, edit and delete items

## Built with

Python 3.11, Flask, Flask-WTF, PostgreSQL, HTML/CSS/Jinja2, pytest,
GitHub Actions and Docker.

## Running it (Windows)

Needs Python 3.11 and PostgreSQL. From the `fashion_finder` folder:

    set PGPASSWORD=your_postgres_password
    setup.bat
    .venv\Scripts\activate
    flask --app fashion_finder run

`setup.bat` installs the packages from `requirements.txt` and creates and
fills the database. Then open http://127.0.0.1:5000. Log in as `admin` to
manage clothing (sample logins are in `database/data/users.csv`).

## Tests

    python -m pytest -v

The tests use a mock database (`tests/conftest.py`), so PostgreSQL
doesn't need to be running. There's a test file for each feature.

## Pipeline

`.github/workflows/ci.yml` runs the tests on GitHub Actions for every
push and pull request to `main`.

## Docker

Add a `.env` file with `DB_USER`, `DB_PASSWORD` and `DATABASE`
(not uploaded to GitHub), then run `docker compose up --build`.

## Branches

Each feature was built on its own branch and merged into `main`:
`feature-1-browse-filter`, `feature-2-user-accounts`,
`feature-3-wishlist` and `feature-4-admin-manage-items`.

## Folder structure

    fashion_finder/
    ├── app/            routes, forms, templates and CSS
    ├── database/       SQL, setup scripts and CSV data
    ├── tests/          pytest tests
    ├── config.py
    ├── fashion_finder.py
    ├── Dockerfile
    ├── docker-compose.yml
    ├── requirements.txt
    └── setup.bat

## Sample data

The clothing items and prices are fictional sample data created with
help from ChatGPT. The brand names are real but the products are not.