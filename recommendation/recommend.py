import mysql.connector
import joblib
import os
from dotenv import load_dotenv

load_dotenv()
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_DIR = os.path.join(BASE_DIR, "models")

products = joblib.load(
    os.path.join(MODEL_DIR, "products.pkl")
)

similarity_matrix = joblib.load(
    os.path.join(MODEL_DIR, "similarity_matrix.pkl")
)

vectorizer = joblib.load(
    os.path.join(MODEL_DIR, "tfidf_vectorizer.pkl")
)


def get_user_behavior(user_id):

    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT keyword
        FROM search_history
        WHERE user_id = %s
        ORDER BY searched_at DESC
    """, (user_id,))

    search_history = cursor.fetchall()

    cursor.execute("""
        SELECT
            o.order_id,
            oi.product_id,
            p.product_name,
            p.brand,
            p.category_id,
            oi.quantity,
            oi.price
        FROM orders o
        JOIN order_items oi
            ON o.order_id = oi.order_id
        JOIN products p
            ON oi.product_id = p.product_id
        WHERE o.user_id = %s
        ORDER BY o.order_date DESC
    """, (user_id,))

    orders = cursor.fetchall()

    cursor.close()
    connection.close()

    return {
        "search_history": search_history,
        "orders": orders
    }


def get_user_preferences(user_id):

    behavior = get_user_behavior(user_id)

    search_history = behavior["search_history"]

    category_preferences = {}
    brand_preferences = {}

    for search in search_history:

        keyword = search["keyword"]

        if not keyword:
            continue

        keyword = str(keyword).lower().strip()

        matching_products = products[
            products["product_name"].str.contains(
                keyword,
                case=False,
                na=False
            )
            |
            products["brand"].str.contains(
                keyword,
                case=False,
                na=False
            )
            |
            products["content"].str.contains(
                keyword,
                case=False,
                na=False
            )
        ]

        if matching_products.empty:
            continue

        matched_categories = set(
            matching_products["category_id"]
        )

        matched_brands = set(
            matching_products["brand"]
        )

        for category in matched_categories:

            category = int(category)

            category_preferences[category] = (
                category_preferences.get(category, 0) + 1
            )

        for brand in matched_brands:

            brand_preferences[brand] = (
                brand_preferences.get(brand, 0) + 1
            )

    return {
        "category_preferences": category_preferences,
        "brand_preferences": brand_preferences
    }


def get_purchase_preferences(user_id):

    behavior = get_user_behavior(user_id)

    orders = behavior["orders"]

    category_preferences = {}
    brand_preferences = {}

    for order in orders:

        category = int(order["category_id"])

        brand = str(
            order["brand"]
        ).lower().strip()

        category_preferences[category] = (
            category_preferences.get(category, 0) + 1
        )

        brand_preferences[brand] = (
            brand_preferences.get(brand, 0) + 1
        )

    return {
        "category_preferences": category_preferences,
        "brand_preferences": brand_preferences
    }


def get_recommendations(
    product_id,
    user_id=None,
    top_n=3
):

    matching_products = products[
        products["product_id"] == product_id
    ]

    if matching_products.empty:
        return []

    product_index = matching_products.index[0]

    selected_product = products.iloc[
        product_index
    ]

    selected_category = selected_product[
        "category_id"
    ]

    selected_brand = selected_product[
        "brand"
    ]

    if user_id is not None:


       

        user_preferences = get_user_preferences(
            user_id
        )

        category_preferences = (
            user_preferences[
                "category_preferences"
            ]
        )

        brand_preferences = (
            user_preferences[
                "brand_preferences"
            ]
        )

        purchase_preferences = (
            get_purchase_preferences(user_id)
        )

        purchase_category_preferences = (
            purchase_preferences[
                "category_preferences"
            ]
        )

        purchase_brand_preferences = (
            purchase_preferences[
                "brand_preferences"
            ]
        )

        behavior = get_user_behavior(user_id)
        
        purchased_product_ids = set(
            order["product_id"]
                for order in behavior["orders"]
        )

    else:

        category_preferences = {}

        brand_preferences = {}

        purchase_category_preferences = {}

        purchase_brand_preferences = {}

        purchased_product_ids = set()

    similarity_scores = list(
        enumerate(
            similarity_matrix[product_index]
        )
    )

    recommendations = []

    MIN_SIMILARITY = 0.03

    for index, similarity in similarity_scores:

        if index == product_index:
            continue

        if float(similarity) < MIN_SIMILARITY:
            continue

        candidate = products.iloc[index]

        if int(candidate["product_id"]) in purchased_product_ids:
            continue

        category_score = (
            1
            if candidate["category_id"] == selected_category
            else 0
        )

        brand_score = (
            1
            if candidate["brand"] == selected_brand
            else 0
        )

        category_preference = (
            category_preferences.get(
                int(candidate["category_id"]),
                0
            )
        )

        brand_preference = (
            brand_preferences.get(
                candidate["brand"],
                0
            )
        )

        purchase_category_preference = (
            purchase_category_preferences.get(
                int(candidate["category_id"]),
                0
            )
        )

        purchase_brand_preference = (
            purchase_brand_preferences.get(
                str(candidate["brand"])
                .lower()
                .strip(),
                0
            )
        )

        max_category_preference = max(
            category_preferences.values(),
            default=1
        )

        max_brand_preference = max(
            brand_preferences.values(),
            default=1
        )

        category_preference_score = (
            category_preference
            /
            max_category_preference
        )

        brand_preference_score = (
            brand_preference
            /
            max_brand_preference
        )

        max_purchase_category = max(
            purchase_category_preferences.values(),
            default=1
        )

        max_purchase_brand = max(
            purchase_brand_preferences.values(),
            default=1
        )

        purchase_category_score = (
            purchase_category_preference
            /
            max_purchase_category
        )

        purchase_brand_score = (
            purchase_brand_preference
            /
            max_purchase_brand
        )

        user_preference_score = (
            0.7 * category_preference_score
            +
            0.3 * brand_preference_score
        )

        purchase_preference_score = (
            0.7 * purchase_category_score
            +
            0.3 * purchase_brand_score
        )

        if category_score == 1:

            base_score = (
                0.75 * float(similarity)
                + 0.15 * category_score
                + 0.10 * brand_score
            )

        else:

            base_score = (
                0.75 * float(similarity)
                + 0.10 * brand_score
                - 0.20
            )

        if user_id is not None:

            final_score = (
                0.70 * base_score
                +
                0.20 * user_preference_score
                +
                0.10 * purchase_preference_score
            )

        else:

            final_score = base_score

        recommendations.append({
            "product_id": int(
                candidate["product_id"]
            ),
            "product_name": candidate[
                "product_name"
            ],
            "brand": candidate["brand"],
            "category_id": int(
                candidate["category_id"]
            ),
            "similarity_score": round(
                float(similarity),
                4
            ),
            "final_score": round(
                float(final_score),
                4
            )
        })

    recommendations.sort(
        key=lambda x: x["final_score"],
        reverse=True
    )

    diverse_recommendations = []
    used_brands = set()

    for recommendation in recommendations:

        if recommendation["brand"] in used_brands:
            continue

        diverse_recommendations.append(
            recommendation
        )

        used_brands.add(
            recommendation["brand"]
        )

        if len(diverse_recommendations) == top_n:
            break

    if len(diverse_recommendations) < top_n:

        for recommendation in recommendations:

            if recommendation in diverse_recommendations:
                continue

            diverse_recommendations.append(
                recommendation
            )

            if len(diverse_recommendations) == top_n:
                break

    return diverse_recommendations



if __name__ == "__main__":

    print("\nUser 1 Behavior:")

    behavior = get_user_behavior(1)

    print(behavior)

    print("\nUser 1 Purchase Preferences:")

    purchase_preferences = (
        get_purchase_preferences(1)
    )

    print(purchase_preferences)

    print("\nUser 1 Preferences:")

    preferences = get_user_preferences(1)

    print(preferences)

    print("\nRecommendations for Product ID 1:")

    for recommendation in get_recommendations(
        1,
        user_id=1,
        top_n=3
    ):
        print(recommendation)

    print("\nRecommendations for Product ID 6:")

    for recommendation in get_recommendations(
        6,
        user_id=1,
        top_n=3
    ):
        print(recommendation)

    print("\nCold-Start Test - Guest User:")



    print("\nRecommendations for Product ID 9:")

    for recommendation in get_recommendations(
        9,
        user_id=1,
        top_n=3
    ):
        print(recommendation)


    print("\nCold-Start Test - New User:")

    for recommendation in get_recommendations(
        1,
        user_id=999,
        top_n=3
    ):
        print(recommendation)


