import pytest

from services.accounts import (
    validate_email, validate_password, validate_username
)


@pytest.mark.parametrize("username", (
    "Виктория",
    "Victoria",
))
def test_validate_username_success(username):
    assert validate_username(username)


@pytest.mark.parametrize("username", (
    None,
    "a",
    "a" * 25,
    " " * 4,
))
def test_validate_username_fail(username):
    assert not validate_username(username)


def test_validate_email_success():
    assert validate_email("vmnurtdinova@kpfu.ru")


@pytest.mark.parametrize("email", (
    None,
    " ",
))
def test_validate_email_fail(email):
    assert not validate_email(email)


def test_validate_password_success():
    assert validate_password("12345678")


@pytest.mark.parametrize("password", (
    None,
    "a",
    "a" * 65,
    " " * 8,
))
def test_validate_password_fail(password):
    assert not validate_password(password)