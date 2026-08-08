import joblib
import pandas as pd
import re


from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


df = pd.read_csv("dataset/products.csv")


print("Dataset shape:")
print(df.shape)


print("\nMissing values:")

print(
    df[
        [
            "product_name",
            "brand",
            "description"
        ]
    ].isnull().sum()
)


def clean_text(text):

    text = str(text)

    text = text.lower()

    text = re.sub(r"[^a-z0-9\s]", " ", text)

    text = re.sub(r"\s+", " ", text)

    return text.strip()


df["product_name"] = df["product_name"].apply(clean_text)

df["brand"] = df["brand"].apply(clean_text)

df["description"] = df["description"].apply(clean_text)


df["content"] = (
    df["product_name"] + " " +
    df["brand"] + " " +
    df["description"]
)


print("\nCleaned product data:")

print(
    df[
        [
            "product_id",
            "product_name",
            "brand",
            "content"
        ]
    ]
)


vectorizer = TfidfVectorizer(
    stop_words="english"
)


tfidf_matrix = vectorizer.fit_transform(
    df["content"]
)

joblib.dump(
    vectorizer,
    "recommendation/models/tfidf_vectorizer.pkl"
)

print("\nTF-IDF matrix shape:")

print(tfidf_matrix.shape)


print("\nNumber of features:")

print(
    len(
        vectorizer.get_feature_names_out()
    )
)


similarity_matrix = cosine_similarity(
    tfidf_matrix
)

joblib.dump(
    similarity_matrix,
    "recommendation/models/similarity_matrix.pkl"
)

joblib.dump(
    df,
    "recommendation/models/products.pkl"
)


print("\nSimilarity matrix shape:")

print(similarity_matrix.shape)


print("\nSimilarity matrix:")

print(similarity_matrix)

def get_recommendations(product_id, top_n=3):

    product_index = df[
        df["product_id"] == product_id
    ].index[0]

    similarity_scores = list(
        enumerate(
            similarity_matrix[product_index]
        )
    )

    similarity_scores = sorted(
        similarity_scores,
        key=lambda x: x[1],
        reverse=True
    )

    recommendations = []

    for index, score in similarity_scores:

        if index == product_index:
            continue

        recommendations.append({
            "product_id": int(
                df.iloc[index]["product_id"]
            ),
            "product_name":
                df.iloc[index]["product_name"],
            "similarity_score":
                round(float(score), 4)
        })

        if len(recommendations) == top_n:
            break

    return recommendations


print("\nRecommendations for Product ID 1:")

recommendations = get_recommendations(1, 3)

for recommendation in recommendations:
    print(recommendation)