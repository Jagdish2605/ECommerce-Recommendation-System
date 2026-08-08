import sys


current_keyword = None
current_count = 0


for line in sys.stdin:

    line = line.strip()

    if not line:
        continue

    keyword, count = line.split("\t", 1)

    count = int(count)

    if current_keyword == keyword:

        current_count += count

    else:

        if current_keyword is not None:
            print(
                f"{current_keyword}\t{current_count}"
            )

        current_keyword = keyword
        current_count = count


if current_keyword is not None:

    print(
        f"{current_keyword}\t{current_count}"
    )