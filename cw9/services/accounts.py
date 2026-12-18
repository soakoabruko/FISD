import re
from secrets import compare_digest

from werkzeug.security import check_password_hash, generate_password_hash

from database import get_db
from database.users import UserRepository, EmailTakenError

from .errors import ConflictError, ValidationError


def validate_username(username):
    return isinstance(username, str) and \
        re.fullmatch(r"[а-яА-ЯёЁa-zA-Z]{3,24}", username) is not None


def validate_email(email):
    return isinstance(email, str) and \
        re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", email) is not None


def validate_password(password):
    return isinstance(password, str) and 8 <= len(password) <= 64 and \
        not password.isspace()


class RegisterUserService:
    def __init__(self, username, email, password, confirm_password):
        self._username = username
        self._email = email
        self._password = password
        self._confirm_password = confirm_password

    def execute(self):
        if not validate_username(self._username) or \
            not validate_email(self._email) or \
            not validate_password(self._password) or \
            not compare_digest(self._password, self._confirm_password):
            raise ValidationError(
                "Имя пользователя состоит из 3-24 латинских букв, цифр или «_». Пароль состоит из 8-64 символов."
            )

        password_hash = generate_password_hash(self._password)
        try:
            with get_db() as db:
                UserRepository(db).create(self._username, self._email, password_hash)
        except EmailTakenError as error:
            raise ConflictError("Эта почта уже занята.") from error


class AuthenticateUserService:
    def __init__(self, email, password):
        self._email = email
        self._password = password

    def execute(self):
        user = None
        if validate_email(self._email) and validate_password(self._password):
            user = UserRepository(get_db()).get_by_email(self._email)
        if user is None or not check_password_hash(user["password_hash"], self._password):
            raise ValidationError("Неверная почта или пароль.")

        return user["id"]


class GetUserService:
    def __init__(self, user_id):
        self._user_id = user_id

    def execute(self):
        return UserRepository(get_db()).get_by_id(self._user_id)