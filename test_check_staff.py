"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
import pytest

from check_staff import (
    check_accuracy, check_completeness, check_consistency, check_timeliness,
    check_uniqueness, check_validity, k_anonymity,
)


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []



def codes(found):
    return [(n, why.split()[0]) for n, why in found]


def test_u2_id_assigned_to_different_name():
    assert codes(check_uniqueness(rows_of(row(), row(firstname="Сүх")))) == [(3, "U2")]


def test_u2_same_owner_different_other_fields_is_not_id_conflict():
    assert check_uniqueness(rows_of(row(), row(room="301"))) == []


@pytest.mark.parametrize("field,value,code", [
    ("email", "", "C1"), ("firstname", "  ", "C1"),
    ("ext_phone", "0", "C2"), ("room", "-", "C2"),
    ("room", "мэдээлэл байхгүй", "C2"), ("room", "мэдээлэл байхгvй", "C2"),
    ("room", " ", "C2"),
])
def test_completeness_detects_missing_and_placeholder(field, value, code):
    assert codes(check_completeness(rows_of(row(**{field: value})))) == [(2, code)]


def test_completeness_clean_including_empty_optional():
    assert check_completeness(rows_of(row(), row(ext_phone="", room=""))) == []


@pytest.mark.parametrize("field,value,code", [
    ("staff_id", "10001", "V1"),
    ("email", "a@b.co; c@d.co", "V2"),
    ("email", "a@b.co c@d.co", "V2"),
    ("email", "a@@b.co", "V3"),
    ("email", "a@b", "V3"),
    ("email", "a@b.co.", "V3"),
    ("ext_phone", "123", "V4"),
    ("room", "304a", "V5"),  # латин a
    ("room", "304А", "V5"),  # кирилл том А
    ("hire_date", "2024-02-30", "V6"),
    ("hire_date", "20260901", "V6"),
    ("hire_date", "2026-09-02", "V7"),
    ("updated_at", "2025/01/01", "V8"),
])
def test_validity_invalid_formats(field, value, code):
    assert codes(check_validity(rows_of(row(**{field: value})))) == [(2, code)]


def test_validity_clean_dates_phone_and_cyrillic_room_suffix():
    assert check_validity(rows_of(row(hire_date="2026-09-01", ext_phone="0001", room="321а"))) == []


def test_validity_does_not_duplicate_completeness():
    rows = rows_of(row(email="", room="мэдээлэл байхгvй", ext_phone="0",
                       hire_date="-", updated_at=" ", staff_id="-"))
    assert check_validity(rows) == []


@pytest.mark.parametrize("field,value,code", [
    ("lastname", "Бoлд", "S1"),  # латин o
    ("firstname", "Бат2", "S1"),
    ("firstname", "Бат  Болд", "S2"),
    ("lastname", " Бат", "S2"),
    ("education", "Магистр ", "S3"),
    ("education", "MSc", "S3"),
    ("job_title", "БАГШ", "S4"),
])
def test_consistency_invalid_variants(field, value, code):
    assert codes(check_consistency(rows_of(row(**{field: value})))) == [(2, code)]


def test_consistency_clean_cyrillic_hyphen_and_controlled_values():
    assert check_consistency(rows_of(row(lastname="Өлзий-Үүр", education="Доктор", job_title="Дэд профессор"))) == []


def test_consistency_does_not_duplicate_completeness():
    assert check_consistency(rows_of(row(lastname="0", firstname="-", education="", job_title=" "))) == []


UNITS = {"U01": "Компьютерийн ухааны тэнхим", "U02": "Программ хангамжийн тэнхим"}


def test_accuracy_unknown_unit_and_mismatching_name():
    found = check_accuracy(rows_of(row(unit_id="U99"), row(unit_id="U02")), UNITS)
    assert codes(found) == [(2, "A1"), (3, "A2")]


def test_accuracy_exact_match():
    assert check_accuracy(rows_of(row(), row(unit_id="U02", unit_name=UNITS["U02"])), UNITS) == []


def test_accuracy_does_not_duplicate_completeness():
    assert check_accuracy(rows_of(row(unit_id=""), row(unit_name="-")), UNITS) == []


def test_timeliness_before_cutoff_is_stale():
    assert codes(check_timeliness(rows_of(row(updated_at="2024-08-31")))) == [(2, "T1")]


def test_timeliness_cutoff_inclusive_and_newer_clean():
    assert check_timeliness(rows_of(row(updated_at="2024-09-01"), row(updated_at="2024-09-02"))) == []


def test_timeliness_does_not_duplicate_invalid_or_missing_date():
    assert check_timeliness(rows_of(row(updated_at="2024-02-30"), row(updated_at="-"))) == []


def test_k_anonymity_exactly_one_match():
    rows = rows_of(row(), row(staff_id="S12345"), row(education="Доктор"))
    assert k_anonymity(rows) == [4]


def test_k_anonymity_custom_qi_and_no_singletons():
    assert k_anonymity(rows_of(row(), row(firstname="Сүх")), qi=("unit_id",)) == []
    assert k_anonymity([]) == []
