import os
import psycopg2
from flask import abort, render_template, request
from app import app
from app.forms import FilterForm


def db_connect():
    #DATABASE_URL is set when running in Docker
    database_url = os.environ.get("DATABASE_URL")

    if database_url:
        return psycopg2.connect(database_url)

    return psycopg2.connect(
        database="fashion_finder",
        user="postgres",
        password=os.environ.get("PGPASSWORD"),
        host="localhost",
        port="5432"
    )


@app.route('/')
@app.route('/index')
def index():
    return render_template("index.html", title="Home")


@app.route('/about')
def about():
    return render_template("about.html", title="About Us")


@app.route('/clothing')
def clothing():
    conn = db_connect()
    cur = conn.cursor()

    cur.execute("SELECT ColourID, ColourName FROM colour ORDER BY ColourName")
    colours = cur.fetchall()

    cur.execute("SELECT CategoryID, CategoryName FROM category ORDER BY CategoryName")
    categories = cur.fetchall()

    form = FilterForm(request.args, meta={"csrf": False})
    form.colour.choices = [(0, "Any colour")] + list(colours)
    form.category.choices = [(0, "Any category")] + list(categories)

    sql = """
        SELECT i.ItemID, i.ItemName, i.Price, b.BrandName
        FROM clothing_item i
        JOIN brand b ON i.BrandID = b.BrandID
    """
    conditions = []
    params = []

    #only filter on the fields the user filled in
    if form.validate():
        if form.colour.data:
            conditions.append("i.ColourID = %s")
            params.append(form.colour.data)
        if form.category.data:
            conditions.append("i.CategoryID = %s")
            params.append(form.category.data)
        if form.max_price.data is not None:
            conditions.append("i.Price <= %s")
            params.append(form.max_price.data)

    if conditions:
        sql += " WHERE " + " AND ".join(conditions)
    sql += " ORDER BY i.ItemID"

    cur.execute(sql, params)
    results = cur.fetchall()

    cur.close()
    conn.close()

    clothing_items = []
    for row in results:
        clothing_items.append({
            "id": row[0],
            "name": row[1],
            "price": row[2],
            "brand": row[3]
        })

    return render_template(
        "clothing.html",
        title="Browse Clothing",
        form=form,
        clothing_items=clothing_items
    )


@app.route('/item/<int:item_id>')
def item_details(item_id):
    conn = db_connect()
    cur = conn.cursor()

    sql = """
        SELECT
            i.ItemName,
            i.Description,
            i.Price,
            b.BrandName,
            cat.CategoryName,
            s.SizeName,
            c.ColourName
        FROM clothing_item i
        JOIN brand b ON i.BrandID = b.BrandID
        JOIN category cat ON i.CategoryID = cat.CategoryID
        JOIN size s ON i.SizeID = s.SizeID
        JOIN colour c ON i.ColourID = c.ColourID
        WHERE i.ItemID = %s
    """

    cur.execute(sql, (item_id,))
    row = cur.fetchone()

    cur.close()
    conn.close()

    if row is None:
        abort(404)

    item = {
        "id": item_id,
        "name": row[0],
        "description": row[1],
        "price": row[2],
        "brand": row[3],
        "category": row[4],
        "size": row[5],
        "colour": row[6]
    }

    return render_template(
        "item_details.html",
        title=item["name"],
        item=item
    )
