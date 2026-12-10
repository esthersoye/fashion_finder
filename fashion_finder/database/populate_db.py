import csv
import os
import psycopg2
from getpass import getpass
from pathlib import Path
from werkzeug.security import generate_password_hash

#DATABASE_URL is set when running in Docker
database_url = os.environ.get("DATABASE_URL")

if database_url:
    connection = psycopg2.connect(database_url)
else:
    password = os.environ.get("PGPASSWORD") or getpass("Enter your PostgreSQL password: ")
    connection = psycopg2.connect(
        host="localhost",
        database="fashion_finder",
        user="postgres",
        password=password
    )

cursor = connection.cursor()
data_folder = Path(__file__).parent / "data"

files = [
    (
        "brand.csv",
        """INSERT INTO brand (BrandID, BrandName)
        VALUES (%s, %s) ON CONFLICT (BrandID) DO NOTHING"""
    ),
    (
        "category.csv",
        """INSERT INTO category (CategoryID, CategoryName)
        VALUES (%s, %s) ON CONFLICT (CategoryID) DO NOTHING"""
    ),
    (
        "size.csv",
        """INSERT INTO size (SizeID, SizeName)
        VALUES (%s, %s) ON CONFLICT (SizeID) DO NOTHING"""
    ),
    (
        "colour.csv",
        """INSERT INTO colour (ColourID, ColourName)
        VALUES (%s, %s) ON CONFLICT (ColourID) DO NOTHING"""
    ),
    (
        "clothing_item.csv",
        """INSERT INTO clothing_item (
            ItemID, ItemName, Description, SizeID, ColourID,
            Price, ImageURL, BrandID, CategoryID
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (ItemID) DO NOTHING"""
    )
]

for filename, query in files:
    with open(data_folder / filename, newline="", encoding="utf-8-sig") as file:
        reader = csv.reader(file)
        next(reader)
        for row in reader:
            if row:
                row = [value.strip() or None for value in row]
                cursor.execute(query, row)

#move the ItemID counter past the CSV ids so new items don't clash
cursor.execute(
    """SELECT setval(
        pg_get_serial_sequence('clothing_item', 'itemid'),
        (SELECT MAX(ItemID) FROM clothing_item)
    )"""
)

#hash the passwords before inserting them
with open(data_folder / "users.csv", newline="", encoding="utf-8-sig") as file:
    reader = csv.reader(file)
    next(reader)
    for row in reader:
        if row:
            username, email, password_text, is_admin = row
            cursor.execute(
                """INSERT INTO users (Username, Email, PasswordHash, IsAdmin)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (Username) DO NOTHING""",
                (username, email, generate_password_hash(password_text), is_admin == "TRUE")
            )

connection.commit()
cursor.close()
connection.close()

print("Data added successfully.")
