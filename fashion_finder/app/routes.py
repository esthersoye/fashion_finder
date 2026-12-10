import os
import psycopg2
from flask import abort, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from app import app
from app.decorators import admin_required, login_required
from app.forms import EmptyForm, FilterForm, ItemForm, LoginForm, RegistrationForm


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
        item=item,
        form=EmptyForm()
    )


@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegistrationForm()

    if form.validate_on_submit():
        conn = db_connect()
        cur = conn.cursor()

        cur.execute(
            "SELECT 1 FROM users WHERE Username = %s OR Email = %s",
            (form.username.data, form.email.data)
        )
        if cur.fetchone():
            cur.close()
            conn.close()
            flash("That username or email is already registered.")
            return render_template("register.html", title="Register", form=form)

        cur.execute(
            """INSERT INTO users (Username, Email, PasswordHash)
            VALUES (%s, %s, %s)""",
            (form.username.data, form.email.data,
             generate_password_hash(form.password.data))
        )
        conn.commit()
        cur.close()
        conn.close()

        flash("Account created. You can now log in.")
        return redirect(url_for("login"))

    return render_template("register.html", title="Register", form=form)


@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()

    if form.validate_on_submit():
        conn = db_connect()
        cur = conn.cursor()
        cur.execute(
            """SELECT UserID, Username, PasswordHash, IsAdmin
            FROM users WHERE Username = %s""",
            (form.username.data,)
        )
        user = cur.fetchone()
        cur.close()
        conn.close()

        #same message for both so it doesn't give away which usernames exist
        if user is None or not check_password_hash(user[2], form.password.data):
            flash("Invalid username or password.")
            return render_template("login.html", title="Log in", form=form)

        session.clear()
        session["user_id"] = user[0]
        session["username"] = user[1]
        session["is_admin"] = user[3]

        flash("Logged in successfully!")
        return redirect(url_for("clothing"))

    return render_template("login.html", title="Log in", form=form)


@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.")
    return redirect(url_for("index"))


@app.route('/wishlist')
@login_required
def wishlist():
    conn = db_connect()
    cur = conn.cursor()

    sql = """
        SELECT i.ItemID, i.ItemName, i.Price, b.BrandName
        FROM wishlist w
        JOIN clothing_item i ON w.ItemID = i.ItemID
        JOIN brand b ON i.BrandID = b.BrandID
        WHERE w.UserID = %s
        ORDER BY w.DateAdded DESC
    """
    cur.execute(sql, (session["user_id"],))
    results = cur.fetchall()

    cur.close()
    conn.close()

    saved_items = []
    for row in results:
        saved_items.append({
            "id": row[0],
            "name": row[1],
            "price": row[2],
            "brand": row[3]
        })

    return render_template(
        "wishlist.html",
        title="My Wishlist",
        saved_items=saved_items,
        form=EmptyForm()
    )


@app.route('/wishlist/add/<int:item_id>', methods=['POST'])
@login_required
def add_to_wishlist(item_id):
    form = EmptyForm()

    if form.validate_on_submit():
        conn = db_connect()
        cur = conn.cursor()
        cur.execute(
            """INSERT INTO wishlist (UserID, ItemID)
            VALUES (%s, %s)
            ON CONFLICT (UserID, ItemID) DO NOTHING""",
            (session["user_id"], item_id)
        )
        conn.commit()
        cur.close()
        conn.close()
        flash("Item saved to your wishlist.")

    return redirect(url_for("item_details", item_id=item_id))


@app.route('/wishlist/remove/<int:item_id>', methods=['POST'])
@login_required
def remove_from_wishlist(item_id):
    form = EmptyForm()

    if form.validate_on_submit():
        conn = db_connect()
        cur = conn.cursor()
        cur.execute(
            "DELETE FROM wishlist WHERE UserID = %s AND ItemID = %s",
            (session["user_id"], item_id)
        )
        conn.commit()
        cur.close()
        conn.close()
        flash("Item removed from your wishlist.")

    return redirect(url_for("wishlist"))


def load_item_choices(cur, form):
    cur.execute("SELECT BrandID, BrandName FROM brand ORDER BY BrandName")
    form.brand.choices = list(cur.fetchall())

    cur.execute("SELECT CategoryID, CategoryName FROM category ORDER BY CategoryName")
    form.category.choices = list(cur.fetchall())

    cur.execute("SELECT SizeID, SizeName FROM size ORDER BY SizeID")
    form.size.choices = list(cur.fetchall())

    cur.execute("SELECT ColourID, ColourName FROM colour ORDER BY ColourName")
    form.colour.choices = list(cur.fetchall())


@app.route('/admin/items')
@admin_required
def admin_items():
    conn = db_connect()
    cur = conn.cursor()

    sql = """
        SELECT i.ItemID, i.ItemName, b.BrandName, i.Price
        FROM clothing_item i
        JOIN brand b ON i.BrandID = b.BrandID
        ORDER BY i.ItemID
    """
    cur.execute(sql)
    results = cur.fetchall()

    cur.close()
    conn.close()

    items = []
    for row in results:
        items.append({
            "id": row[0],
            "name": row[1],
            "brand": row[2],
            "price": row[3]
        })

    return render_template(
        "admin_items.html",
        title="Manage Clothing",
        items=items,
        form=EmptyForm()
    )


@app.route('/admin/items/add', methods=['GET', 'POST'])
@admin_required
def add_item():
    form = ItemForm()

    conn = db_connect()
    cur = conn.cursor()
    load_item_choices(cur, form)

    if form.validate_on_submit():
        cur.execute(
            """INSERT INTO clothing_item
                (ItemName, Description, Price, BrandID, CategoryID, SizeID, ColourID)
            VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (form.name.data, form.description.data, form.price.data,
             form.brand.data, form.category.data, form.size.data,
             form.colour.data)
        )
        conn.commit()
        cur.close()
        conn.close()

        flash(f"{form.name.data} was added.")
        return redirect(url_for("admin_items"))

    cur.close()
    conn.close()

    return render_template(
        "item_form.html",
        title="Add Clothing Item",
        form=form
    )


@app.route('/admin/items/<int:item_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_item(item_id):
    form = ItemForm()

    conn = db_connect()
    cur = conn.cursor()
    load_item_choices(cur, form)

    cur.execute(
        """SELECT ItemName, Description, Price, BrandID, CategoryID, SizeID, ColourID
        FROM clothing_item WHERE ItemID = %s""",
        (item_id,)
    )
    row = cur.fetchone()

    if row is None:
        cur.close()
        conn.close()
        abort(404)

    if form.validate_on_submit():
        cur.execute(
            """UPDATE clothing_item
            SET ItemName = %s, Description = %s, Price = %s,
                BrandID = %s, CategoryID = %s, SizeID = %s, ColourID = %s
            WHERE ItemID = %s""",
            (form.name.data, form.description.data, form.price.data,
             form.brand.data, form.category.data, form.size.data,
             form.colour.data, item_id)
        )
        conn.commit()
        cur.close()
        conn.close()

        flash(f"{form.name.data} was updated.")
        return redirect(url_for("admin_items"))

    cur.close()
    conn.close()

    if request.method == "GET":
        form.name.data = row[0]
        form.description.data = row[1]
        form.price.data = row[2]
        form.brand.data = row[3]
        form.category.data = row[4]
        form.size.data = row[5]
        form.colour.data = row[6]

    return render_template(
        "item_form.html",
        title="Edit Clothing Item",
        form=form
    )


@app.route('/admin/items/<int:item_id>/delete', methods=['POST'])
@admin_required
def delete_item(item_id):
    #ON DELETE CASCADE also removes it from any wishlists
    form = EmptyForm()

    if form.validate_on_submit():
        conn = db_connect()
        cur = conn.cursor()
        cur.execute("DELETE FROM clothing_item WHERE ItemID = %s", (item_id,))
        conn.commit()
        cur.close()
        conn.close()
        flash("Item deleted.")

    return redirect(url_for("admin_items"))
