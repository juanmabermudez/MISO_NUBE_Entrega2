class HttpError(Exception):
    """Base class for custom HTTP exceptions."""

    def __init__(self, code: int, description: str):
        self.code = code
        self.description = description
        super().__init__(self.description)


class BadRequest(HttpError):
    def __init__(self, description: str = "Bad Request"):
        super().__init__(400, description)


class Unauthorized(HttpError):
    def __init__(self, description: str = "Unauthorized"):
        super().__init__(401, description)


class Forbidden(HttpError):
    def __init__(self, description: str = "Forbidden"):
        super().__init__(403, description)


class NotFound(HttpError):
    def __init__(self, description: str = "Not Found"):
        super().__init__(404, description)


class PreconditionFailed(HttpError):
    def __init__(self, description: str = "Precondition Failed"):
        super().__init__(412, description)


class ServiceUnavailable(HttpError):
    def __init__(self, description: str = "Service Unavailable"):
        super().__init__(503, description)
