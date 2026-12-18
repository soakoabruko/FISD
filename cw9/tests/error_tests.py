import pytest

from services.accounts import RegisterUserService
from services.errors import (
    ConflictError,
    NotFoundError,
    PermissionDeniedError,
    ValidationError,
)
from services.recipes import GetManagedRecipeService, GetRecipeDetailService


def test_conflict_error(app):
    with app.app_context():
        service = RegisterUserService(
            "Виктория",
            "vmnurtdinova@kpfu.ru",
            "12345678",
            "12345678",
        )
        with pytest.raises(ConflictError):
            service.execute()


def test_not_found_error(app):
    with app.app_context():
        service = GetRecipeDetailService(4, None)
        with pytest.raises(NotFoundError):
            service.execute()


def test_permission_denied_error(app):
    with app.app_context():
        service = GetManagedRecipeService(1, None)
        with pytest.raises(PermissionDeniedError):
            service.execute()


def test_validation_error(app):
    with app.app_context():
        service = RegisterUserService("", "", "", "")
        with pytest.raises(ValidationError):
            service.execute()