"""Зөвхөн анхны хэрэгжүүлэлтээс гаргасан characterization тестүүд.

Эдгээр нь зөвхөн засварын өмнөх кодод зориулсан туршилт. Эцсийн бизнес
шаардлагын regression suite биш тул pyproject.toml-ийн testpaths-д орохгүй.
"""
import pytest
from validators import is_valid_email, password_strength


@pytest.mark.parametrize("email, expected", [
    ("plain", False), ("a@test.com", False), ("a@domain.com", True),
    ("a@b", True), ("@b.com", True), ("a@@b.com", True),
    ("a@TEST.COM", True),
])
def test_email_implementation(email, expected):
    assert is_valid_email(email) is expected


@pytest.mark.parametrize("pw, expected", [
    ("abc123", "weak"), ("abcdefgh", "medium"), ("12345678", "medium"),
    ("abcd1234", "strong"), ("!!!!!!!!", "medium"),
])
def test_password_implementation(pw, expected):
    assert password_strength(pw) == expected
