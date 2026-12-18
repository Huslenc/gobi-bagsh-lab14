#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
import unicodedata
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


REQUIRED = (
    "staff_id", "lastname", "firstname", "unit_id", "unit_name",
    "job_title", "education", "email", "hire_date", "updated_at",
)
OPTIONAL = ("ext_phone", "room")
JOB_TITLES = {
    "Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш",
    "Мэргэжилтэн", "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч",
    "Инженер", "Менежер",
}
EDUCATIONS = {"Бакалавр", "Магистр", "Доктор"}
STALE_BEFORE = date(2024, 9, 1)
EMAIL = re.compile(r"[^\s@,;]+@[^\s@,;.]+(?:\.[^\s@,;.]+)+")


def placeholder(value):
    """Тольд нэрлэсэн орлуулагчид; 'байхгvй'-г мөн танина."""
    normalized = value.strip().casefold()
    return normalized.replace("v", "ү") in {"-", "0", "мэдээлэл байхгүй"}


def missing(value):
    return not value.strip() or placeholder(value)


def cyrillic_letter(char):
    return char.isalpha() and "CYRILLIC" in unicodedata.name(char, "")


def parse_date(value):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    found = []
    seen = set()
    owners = {}
    for n, r in rows:
        key = tuple(sorted(r.items()))
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
        seen.add(key)
        staff_id = r["staff_id"]
        names = (r["lastname"], r["firstname"])
        if not missing(staff_id) and all(not missing(name) for name in names):
            if staff_id in owners and owners[staff_id] != names:
                found.append((n, "U2 staff_id өөр овог/нэртэй хүнд давхар олгогдсон"))
            else:
                owners[staff_id] = names
    return found


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    found = []
    for n, r in rows:
        for field in REQUIRED + OPTIONAL:
            value = r[field]
            if placeholder(value) or (field in OPTIONAL and value and not value.strip()):
                found.append((n, f"C2 {field} орлуулагч утга {value!r}"))
            elif field in REQUIRED and not value.strip():
                found.append((n, f"C1 {field} хоосон"))
    return found


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    found = []
    for n, r in rows:
        staff_id = r["staff_id"]
        if not missing(staff_id) and not re.fullmatch(r"S[0-9]{5}", staff_id):
            found.append((n, "V1 staff_id формат"))
        email = r["email"]
        if not missing(email):
            # Хоёр тусдаа хаяг ба нэг хаягийн @@ алдааг ялгана.
            tokens = re.split(r"[,;\s]+", email)
            if sum("@" in token for token in tokens) > 1:
                found.append((n, "V2 нэг нүдэнд олон email"))
            elif EMAIL.fullmatch(email) is None:
                found.append((n, "V3 email формат"))
        phone = r["ext_phone"]
        if not missing(phone) and not re.fullmatch(r"[0-9]{4}", phone):
            found.append((n, "V4 ext_phone формат"))
        room = r["room"]
        if not missing(room):
            number_ok = re.fullmatch(r"[0-9]{3}", room[:3]) is not None
            suffix_ok = len(room) == 3 or (
                len(room) == 4 and cyrillic_letter(room[3]) and room[3].islower()
            )
            if not (number_ok and suffix_ok):
                found.append((n, "V5 room формат"))
        hired = r["hire_date"]
        if not missing(hired):
            parsed = parse_date(hired)
            if parsed is None:
                found.append((n, "V6 hire_date формат/хүчинтэй огноо"))
            elif parsed > AS_OF:
                found.append((n, "V7 hire_date as-of огнооноос хойш"))
        updated = r["updated_at"]
        if not missing(updated) and parse_date(updated) is None:
            found.append((n, "V8 updated_at формат/хүчинтэй огноо"))
    return found


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    found = []
    for n, r in rows:
        for field in ("lastname", "firstname"):
            value = r[field]
            if missing(value):
                continue
            if any(not (cyrillic_letter(char) or char == "-" or char.isspace()) for char in value):
                found.append((n, f"S1 {field} кирилл бус тэмдэгт"))
            if any(char.isspace() for char in value):
                found.append((n, f"S2 {field} илүү зай"))
        if not missing(r["education"]) and r["education"] not in EDUCATIONS:
            found.append((n, "S3 education стандарт жагсаалтаас гадуур"))
        if not missing(r["job_title"]) and r["job_title"] not in JOB_TITLES:
            found.append((n, "S4 job_title стандарт жагсаалтаас гадуур"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    found = []
    for n, r in rows:
        key, name = r["unit_id"], r["unit_name"]
        if missing(key):
            continue
        if key not in units:
            found.append((n, "A1 unit_id лавлахад байхгүй"))
        elif not missing(name) and units[key] != name:
            found.append((n, "A2 unit_name лавлахын нэртэй зөрсөн"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    found = []
    for n, r in rows:
        updated = parse_date(r["updated_at"])
        if updated is not None and updated < STALE_BEFORE:
            found.append((n, "T1 updated_at 2 жилээс илүү хуучирсан"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Түүхий QI хослолыг яг тааруулж, ганц давтамжтай мөрүүдийг буцаана."""
    keys = [(n, tuple(r[field] for field in qi)) for n, r in rows]
    counts = Counter(key for _, key in keys)
    return [n for n, key in keys if counts[key] == 1]


# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        print(f"{dim:<14}{b:>15}{100 * (total - b) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
