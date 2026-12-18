class ValidationError(ValueError):
    pass


class ConflictError(Exception):
    pass


class NotFoundError(Exception):
    pass


class PermissionDeniedError(Exception):
    pass