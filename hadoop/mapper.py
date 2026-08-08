import sys
import csv

reader = csv.reader(sys.stdin)

for row in reader:

    if len(row) < 2:
        continue

    if row[0].strip().lower() == "user_id":
        continue

    keyword = row[1].strip()

    if not keyword:
        continue

    print(f"{keyword.lower()}\t1")