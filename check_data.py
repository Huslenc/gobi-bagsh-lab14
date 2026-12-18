#!/usr/bin/env python3
"""Синтетик хэрэглэгчийн CSV-ийн таван төрлийн чанарын шалгалт."""
import csv
import re
import sys
from collections import defaultdict

FIELDS = ("name", "email", "age", "country", "role")
EXPECTED_COUNT = 20
EMAIL = re.compile(r"[^\s@,;]+@[^\s@,;.]+(?:\.[^\s@,;.]+)+")


def check_data(path):
    problems = []
    seen = defaultdict(list)
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != list(FIELDS):
            problems.append("Мөр 1: буруу CSV толгой (name,email,age,country,role шаардлагатай)")
        rows = list(reader)
    if len(rows) != EXPECTED_COUNT:
        problems.append(f"Мөрийн тоо: {len(rows)} — {EXPECTED_COUNT} байх ёстой")
    for n, row in enumerate(rows, start=2):
        for field in FIELDS:
            if not (row.get(field) or "").strip():
                problems.append(f"Мөр {n}: {field} хоосон")
        email = (row.get("email") or "").strip()
        if email:
            if EMAIL.fullmatch(email) is None:
                problems.append(f"Мөр {n}: email={email!r} — формат буруу")
            seen[email.casefold()].append(n)
        age = (row.get("age") or "").strip()
        if age:
            try:
                value = int(age)
            except ValueError:
                problems.append(f"Мөр {n}: age={age!r} — бүхэл тоо биш")
            else:
                if not 0 < value < 120:
                    problems.append(f"Мөр {n}: age={value} — мужаас гадуур (0<age<120)")
    for email, nums in seen.items():
        if len(nums) > 1:
            numbers = ", ".join(map(str, nums))
            problems.append(f"Мөр {numbers}: {email} давхардсан")
    print(f"Файл: {path} | Өгөгдлийн мөр: {len(rows)}")
    for problem in problems:
        print("  " + problem)
    print(f"Нийт асуудал: {len(problems)}")
    return problems


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Хэрэглээ: python3 check_data.py users.csv")
    sys.exit(1 if check_data(sys.argv[1]) else 0)
