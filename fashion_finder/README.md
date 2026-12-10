# Fashion Finder

Fashion Finder is a Flask web service for browsing clothing from several
brands in one place. It was built by Esther Aribasoye (R00247121) for
INFO8021 DevOps Strategy and Automation at MTU.

## Who it is for

Students and everyday online shoppers aged roughly 18 to 25 who shop at
trendy and streetwear brands such as Urban Outfitters, House of CB and
Oh Polly. They want to compare items across brands, stay within a set
budget and keep a list of pieces they like, without opening several
shop websites.

## What it does

| Page / feature | What the user can do |
| --- | --- |
| Home and About Us | Basic pages explaining the service (no database use) |
| Feature 1: Browse and filter | See all clothing, filter by colour, category and maximum price, and open an item's full details |
| Feature 2: User accounts | Register, log in and log out. Passwords are stored only as Werkzeug hashes |
| Feature 3: Wishlist | Logged-in users save items to a personal wishlist and remove them |
| Feature 4: Manage clothing | The administrator adds, edits and deletes clothing items |

## Technologies

| Area | Tool |
| --- | --- |
| Back end | Python 3.11, Flask 3.1, Flask-WTF / WTForms |
| Front end | HTML5, CSS3, Jinja2 templates |
| Database | PostgreSQL (psycopg2) |
| Testing | pytest, pytest-flask, monkeypatch and MagicMock |
| Version control | Git and GitHub, one branch per feature |
| Pipeline | GitHub Actions (`.github/workflows/ci.yml`) |
| Containerisation | Docker and Docker Compose |

## Database

Seven tables: `brand`, `category`, `size`, `colour`, `clothing_item`,
`users` and `wishlist`.

- `clothing_item` has foreign keys to `brand`, `category`, `size` and `colour`.
- `wishlist` links `users` and `clothing_item` (many-to-many), with a
  composite primary key of `UserID` and `ItemID`.
- `database/initialise_db.py` creates the database and runs `create_tables.sql`.
- `database/populate_db.py` loads the CSV files in `database/data`,
  including `users.csv`. Each password is hashed with Werkzeug's
  `generate_password_hash()` before it is inserted.

## Running the app locally (Windows)

You need Python 3.11 and PostgreSQL installed.

```
set PGPASSWORD=your_postgres_password
setup.bat
.venv\Scripts\activate
flask --app fashion_finder run
```

`setup.bat` creates the `.venv` virtual environment, installs every
package from `requirements.txt`, then runs the two database scripts to
create and populate the database. If `PGPASSWORD` is not set, the
scripts ask for the password.

Open http://127.0.0.1:5000. Sample logins are in
`database/data/users.csv`. Log in as `admin` to manage clothing.

## Running with Docker

Create a `.env` file in the top folder (it is listed in `.gitignore`, so
it is never uploaded to GitHub):

```
DB_PASSWORD=fashion2026
DB_USER=esther
DATABASE=fashion_finder
```

Then run:

```
docker compose up --build
```

This starts two containers. The PostgreSQL container creates the tables
from `create_tables.sql` the first time it starts. The web container
runs `populate_db.py` and then starts Flask on http://localhost:5000.
`db_connect()` uses the `DATABASE_URL` environment variable when it runs
in Docker, and the local database otherwise.

## Running the tests

```
pytest -v
```

The `mock_db` fixture in `tests/conftest.py` uses `monkeypatch` and
`MagicMock` to replace `db_connect()` with a fake connection, so the
tests do not need a live database. There is a test file for the basic
pages and one for each feature, with a test for each route.

## CI/CD pipeline

`.github/workflows/ci.yml` runs on GitHub Actions (Windows) for every
push and pull request to `main`:

1. Checks out the repository
2. Sets up Python 3.11
3. Installs the packages in `requirements.txt`
4. Runs the pytest suite

## Branches

| Branch | Content |
| --- | --- |
| `main` | Basic web service, with each feature merged in through a pull request |
| `feature-1-browse-filter` | Feature 1 |
| `feature-2-user-accounts` | Feature 2 |
| `feature-3-wishlist` | Feature 3 |
| `feature-4-admin-manage-items` | Feature 4 |

## Project structure

```
fashion_finder/
├── .github/workflows/ci.yml   CI/CD pipeline
├── app/
│   ├── __init__.py            creates the Flask app
│   ├── decorators.py          login_required and admin_required
│   ├── errors.py              404 and database error pages
│   ├── forms.py               Flask-WTF forms
│   ├── routes.py              db_connect() and all page routes
│   ├── static/style.css
│   └── templates/             Jinja2 templates
├── database/
│   ├── create_tables.sql
│   ├── initialise_db.py
│   ├── populate_db.py
│   └── data/                  CSV sample data and users.csv
├── tests/                     pytest tests, one file per feature
├── config.py                  settings read from environment variables
├── fashion_finder.py          app entry point
├── Dockerfile
├── docker-compose.yml         web and database containers
├── requirements.txt
└── setup.bat                  automated package install and database setup
```

## Sample data and AI use

The clothing items and prices are fictional sample data created with
help from ChatGPT. The brand names are real but the products are not.
AI assistance was also used when writing code, as permitted for this module.
