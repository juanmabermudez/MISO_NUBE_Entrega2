class HttpError(Exception):
    """Base HTTP error class."""

    code = 422
    description = "Error"


class Unauthorized(HttpError):
    """Unauthorized error."""

    code = 401
    description = "Unauthorized"


class IncompleteParams(HttpError):
    """Incomplete parameters error."""

    code = 400
    description = "Bad request"


class InvalidParam(HttpError):
    """Invalid parameter error."""

    code = 400
    description = "Bad param"


class PostNotFoundError(HttpError):
    """Post not found error."""

    code = 404
    description = "Post does not exist"


class InvalidParamFormat(HttpError):
    """Invalid parameter format error."""

    code = 412
    description = "Bad request"


class InvalidUUIDError(InvalidParam):
    """Invalid UUID error."""

    code = 400
    description = "Bad param"


class InvalidExpireAtError(InvalidParamFormat):
    """Invalid expireAt error."""

    code = 412
    description = "La fecha expiración no es válida"


class ExternalError(HttpError):
    """External service error."""

    code = 422
    description = "External error"

    def __init__(self, code: int):
        self.code = code
        super().__init__()
