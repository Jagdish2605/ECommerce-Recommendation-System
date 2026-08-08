import sys
import os
import csv
sys.path.append(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)
from flask import Flask, jsonify, request
from flask_cors import CORS
from models.db import get_connection
from recommendation.recommend import get_recommendations
app = Flask(__name__)
CORS(app)

@app.route("/")
def home():
    return "E-Commerce Recommendation System Backend is Running!"


@app.route("/api/products", methods=["GET"])
def get_products():

    connection = get_connection()

    cursor = connection.cursor(dictionary=True)

    cursor.execute("SELECT * FROM products")

    products = cursor.fetchall()

    cursor.close()
    connection.close()

    return jsonify(products)

@app.route("/api/search", methods=["GET"])
def search_products():

    query = request.args.get("query")
    search = "%" + query + "%"

    connection = get_connection()

    cursor = connection.cursor(dictionary=True)

    sql = """
    SELECT *
    FROM products
    WHERE product_name LIKE %s
       OR brand LIKE %s
       OR description LIKE %s
"""

    cursor.execute(sql, (search, search, search))

    products = cursor.fetchall()

    cursor.close()
    connection.close()

    return jsonify(products)

@app.route("/api/recommend/<int:product_id>", methods=["GET"])
def recommend_products(product_id):

    user_id = request.args.get(
        "user_id",
        default=None,
        type=int
    )

    recommendations = get_recommendations(
        product_id=product_id,
        user_id=user_id,
        top_n=3
    )

    if not recommendations:
        return jsonify({
            "message": "No recommendations found"
        }), 404

    return jsonify({
        "product_id": product_id,
        "user_id": user_id,
        "recommendations": recommendations
    })
@app.route("/api/register", methods=["POST"])
def register():

    data = request.get_json()

    full_name = data.get("full_name")
    email = data.get("email")
    password = data.get("password")

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    # Check if email already exists
    cursor.execute(
        "SELECT * FROM users WHERE email = %s",
        (email,)
    )

    existing_user = cursor.fetchone()

    if existing_user:
        cursor.close()
        connection.close()
        return jsonify({"message": "Email already registered"}), 400

    # Insert new user
    cursor.execute("""
        INSERT INTO users (full_name, email, password)
        VALUES (%s, %s, %s)
    """, (full_name, email, password))

    connection.commit()

    cursor.close()
    connection.close()

    return jsonify({"message": "User registered successfully"}), 201


@app.route("/api/login", methods=["POST"])
def login():

    data = request.get_json()

    email = data.get("email")
    password = data.get("password")

    connection = get_connection()

    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT *
        FROM users
        WHERE email = %s
    """, (email,))

    user = cursor.fetchone()

    cursor.close()
    connection.close()

    if not user:
        return jsonify({
            "message": "User not found"
        }), 404

    if user["password"] != password:
        return jsonify({
            "message": "Invalid password"
        }), 401

    return jsonify({
        "message": "Login successful",
        "user": {
            "user_id": user["user_id"],
            "full_name": user["full_name"],
            "email": user["email"]
        }
    }), 200
    
    

@app.route("/api/search-history", methods=["POST"])
def save_search_history():

    data = request.get_json()

    user_id = data.get("user_id")
    keyword = data.get("keyword")

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO search_history (user_id, keyword)
        VALUES (%s, %s)
    """, (user_id, keyword))

    connection.commit()

    cursor.close()
    connection.close()

    return jsonify({
        "message": "Search history saved successfully"
    }), 201



@app.route("/api/analytics/search", methods=["GET"])
def get_search_analytics():

    base_dir = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
        )
    )

    analytics_file = os.path.join(
        base_dir,
        "analytics",
        "search_analytics.csv"
    )

    if not os.path.exists(analytics_file):

        return jsonify({
            "message": "Analytics file not found"
        }), 404

    analytics = []

    with open(
        analytics_file,
        "r",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:

            analytics.append({
                "keyword": row["keyword"],
                "search_count": int(
                    row["search_count"]
                )
            })

    total_searches = sum(
        item["search_count"]
        for item in analytics
    )

    most_searched = (
        max(
            analytics,
            key=lambda x: x["search_count"]
        )
        if analytics
        else None
    )

    return jsonify({
        "total_searches": total_searches,
        "most_searched": most_searched,
        "analytics": analytics
    })

@app.route("/api/orders", methods=["POST"])
def create_order():

    data = request.get_json()

    user_id = data.get("user_id")
    total_amount = data.get("total_amount")

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    # Check if user exists
    cursor.execute(
        "SELECT * FROM users WHERE user_id = %s",
        (user_id,)
    )

    user = cursor.fetchone()

    if not user:
        cursor.close()
        connection.close()
        return jsonify({
            "message": "User not found"
        }), 404

    # Insert order
    cursor.execute("""
        INSERT INTO orders (user_id, total_amount)
        VALUES (%s, %s)
    """, (user_id, total_amount))

    connection.commit()

    order_id = cursor.lastrowid

    cursor.close()
    connection.close()

    return jsonify({
        "message": "Order placed successfully",
        "order_id": order_id
    }), 201
    
@app.route("/api/product/<int:product_id>", methods=["GET"])
def get_product(product_id):

    connection = get_connection()

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT *
        FROM products
        WHERE product_id = %s
    """

    cursor.execute(query, (product_id,))

    product = cursor.fetchone()

    cursor.close()
    connection.close()

    if product:
        return jsonify(product)

    return jsonify({"message": "Product not found"}), 404


if __name__ == "__main__":
    print(app.url_map)
    app.run(debug=True)