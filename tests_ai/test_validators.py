import pytest
from validators import is_valid_email, password_strength


@pytest.mark.parametrize("email, expected", [
    pytest.param("a@b.co", True, id="valid"),
    pytest.param("a@sub.b.co", True, id="subdomain"),
    pytest.param("", False, id="empty"),
    pytest.param("ab.com", False, id="no-at"),
    pytest.param("a@@b.co", False, id="multiple-at"),
    pytest.param("a.b@com", False, id="no-dot-in-domain"),
    pytest.param("a@b", False, id="no-dot"),
    pytest.param("@b.co", False, id="empty-local"),
    pytest.param("a@test.com", False, id="blocked-domain"),
    pytest.param("a@TEST.COM", False, id="blocked-domain-uppercase"),
    pytest.param("a@not-test.com", True, id="not-blocked-domain"),
    pytest.param("a@.com", True, id="dot-only-prefix-literal-spec"),
])
def test_is_valid_email(email, expected):
    assert is_valid_email(email) is expected


@pytest.mark.parametrize("pw, expected", [
    pytest.param("", "weak", id="empty"),
    pytest.param("abc1234", "weak", id="seven-with-digit-and-letter"),
    pytest.param("abcd1234", "strong", id="eight-with-digit-and-letter"),
    pytest.param("abcdefghi", "medium", id="letters-only"),
    pytest.param("12345678", "medium", id="digits-only"),
    pytest.param("!!!!!!!!", "medium", id="neither"),
    pytest.param("Abcdefg!", "medium", id="letters-and-symbol"),
    pytest.param("1234567!", "medium", id="digits-and-symbol"),
    pytest.param("abc123456", "strong", id="nine-with-digit-and-letter"),
])
def test_password_strength(pw, expected):
    assert password_strength(pw) == expected
