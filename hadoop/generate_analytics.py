import csv
import os


BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

ANALYTICS_DIR = os.path.join(
    BASE_DIR,
    "analytics"
)

INPUT_FILE = os.path.join(
    ANALYTICS_DIR,
    "hadoop_output.txt"
)

OUTPUT_FILE = os.path.join(
    ANALYTICS_DIR,
    "search_analytics.csv"
)


if not os.path.exists(INPUT_FILE):

    print("Hadoop output file not found.")

    exit()


rows = []


with open(
    INPUT_FILE,
    "r",
    encoding="utf-8"
) as file:

    for line in file:

        line = line.strip()

        if not line:
            continue

        parts = line.split("\t")

        if len(parts) != 2:
            continue

        keyword = parts[0].strip()
        search_count = int(parts[1].strip())

        rows.append(
            {
                "keyword": keyword,
                "search_count": search_count
            }
        )


rows.sort(
    key=lambda x: x["search_count"],
    reverse=True
)


with open(
    OUTPUT_FILE,
    "w",
    newline="",
    encoding="utf-8"
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=[
            "keyword",
            "search_count"
        ]
    )

    writer.writeheader()

    writer.writerows(rows)


print("Analytics generated successfully.")

print(
    f"File: {OUTPUT_FILE}"
)

print("\nSearch Analytics:")

for row in rows:

    print(
        f"{row['keyword']}: "
        f"{row['search_count']}"
    )