import mysql.connector
import csv
import os
from dotenv import load_dotenv

load_dotenv()
BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

LOG_FILE = os.path.join(
    BASE_DIR,
    "logs",
    "search_logs.csv"
)


connection = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME")
)

cursor = connection.cursor(dictionary=True)

cursor.execute("""
    SELECT
        user_id,
        keyword,
        searched_at
    FROM search_history
    ORDER BY searched_at ASC
""")

search_logs = cursor.fetchall()

cursor.close()
connection.close()


with open(
    LOG_FILE,
    "w",
    newline="",
    encoding="utf-8"
) as file:

    writer = csv.writer(file)

    writer.writerow([
        "user_id",
        "keyword",
        "searched_at"
    ])

    for log in search_logs:

        writer.writerow([
            log["user_id"],
            log["keyword"],
            log["searched_at"]
        ])


print("Search logs generated successfully.")
print("Total logs:", len(search_logs))
print("File:", LOG_FILE)