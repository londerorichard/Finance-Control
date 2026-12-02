class ResourceNotFoundError(Exception):
    pass


class ResourceAlreadyExistsError(Exception):
    pass


class InvalidCredentialsError(Exception):
    pass


class PermissionDeniedError(Exception):
    pass


class BusinessRuleViolationError(Exception):
    pass