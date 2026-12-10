# Fashion Finder

Fashion Finder is a Flask web service for browsing clothing from several brands in one place. It was built by Esther Aribasoye (R00247121) for INFO8021 DevOps Strategy and Automation at MTU.

## Who it's for

Shoppers aged roughly 18 to 25 who buy from trendy and streetwear brands. They want to compare items across brands, stay within a budget and keep a list of pieces they like, without opening lots of shop websites.

## Features

- Home and About Us pages
- Feature 1: browse all clothing, filter by colour, category and maximum price, and view an item's details
- Feature 2: register, log in and log out (passwords are stored as hashes)
- Feature 3: logged-in users can add items to a wishlist and remove them
- Feature 4: the admin can add, edit and delete clothing items

## Built with

Python 3.11, Flask, Flask-WTF, PostgreSQL (psycopg2), pytest, GitHub Actions and Docker.

## Running it (Windows)

You need Python 3.11 and PostgreSQL installed.

```
cd fashion_finder
set PGPASSWORD=your_postgres_password
setup.bat
.venv\Scripts\activate
flask --app fashion_finder run
```

`setup.bat` creates the virtual environment, installs the packages in `requirements.txt`, then creates and fills the database. Open http://127.0.0.1:5000. Log in as `admin` to manage clothing.

## Tests

```
pytest -v
```

The tests use a fake database connection, so no live database is needed. There is a test file for the basic pages and one for each feature.

## Pipeline

`.github/workflows/ci.yml` runs on every push and pull request to `main`. It installs the packages and runs the tests.

## Docker

Create a `.env` file in the `fashion_finder` folder with `DB_PASSWORD`, `DB_USER` and `DATABASE`, then run:

```
docker compose up --build
```

This starts a PostgreSQL container and the web app on http://localhost:5000. The `.env` file is in `.gitignore`, so it is never uploaded.

## Branches

Each feature was built on its own branch and merged into `main` with a pull request:

- feature-1-browse-filter
- feature-2-user-accounts
- feature-3-wishlist
- feature-4-manage-clothing

## Folder structure

```
.github/workflows/ci.yml
fashion_finder/
    app/             routes, forms, templates and CSS
    database/        create_tables.sql, setup scripts and CSV data
    tests/           one test file per feature
    config.py
    fashion_finder.py
    Dockerfile
    docker-compose.yml
    requirements.txt
    setup.bat
README.md
```

## Sample data

The clothing items and prices are fictional sample data created with help from ChatGPT. The brand names are real but the products are not.
