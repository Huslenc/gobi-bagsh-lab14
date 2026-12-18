#!/usr/bin/env python3
"""CSV-ийн бүх баганын өвөрмөц болон хоосон утгыг профайлдах."""
import csv
import sys
from collections import Counter


def main(path):
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        fields = reader.fieldnames
    print(f"Нийт өгөгдлийн мөр: {len(rows)}")
    for field in fields:
        values = Counter(r[field] for r in rows)
        print(f"{field}: өвөрмөц={len(values)}, хоосон/зайтай={sum(c for v, c in values.items() if not v.strip())}")
        if len(values) <= 15:
            for value, count in values.most_common():
                print(f"  {value!r}: {count}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Хэрэглээ: python3 profile_staff.py staff.csv")
    main(sys.argv[1])
