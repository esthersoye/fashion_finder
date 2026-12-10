import psycopg2
from flask import render_template
from app import app


@app.errorhandler(404)
def not_found_error(error):
    return render_template(
        "error.html",
        title="Page not found",
        message="Sorry, we could not find that page."
    ), 404


@app.errorhandler(psycopg2.OperationalError)
def database_error(error):
    return render_template(
        "error.html",
        title="Database unavailable",
        message="The clothing database is not available right now. "
                "Please try again later."
    ), 503
