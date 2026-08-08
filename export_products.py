import csv
import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()
connection = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME")
)

cursor = connection.cursor(dictionary=True)

cursor.execute("""
    SELECT
        product_id,
        product_name,
        brand,
        category_id,
        description,
        price,
        stock,
        image_url
    FROM products
""")

products = cursor.fetchall()

with open("dataset/products.csv", "w", newline="", encoding="utf-8") as file:

    fieldnames = [
        "product_id",
        "product_name",
        "brand",
        "category_id",
        "description",
        "price",
        "stock",
        "image_url"
    ]

    writer = csv.DictWriter(
        file,
        fieldnames=fieldnames
    )

    writer.writeheader()
    writer.writerows(products)

cursor.close()
connection.close()

print(f"{len(products)} products exported successfully.")