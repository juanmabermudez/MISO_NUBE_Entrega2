class HttpError(Exception):
    """
    Base class for custom HTTP exceptions.
    """

    def __init__(self, code: int, description: str):
        self.code = code
        self.description = description
        super().__init__(self.description)


class BadRequest(HttpError):
    def __init__(self, description: str = "Bad Request"):
        super().__init__(400, description)


class NotFound(HttpError):
    def __init__(self, description: str = "Not Found"):
        super().__init__(404, description)


class InternalServerError(HttpError):
    def __init__(self, description: str = "Internal Server Error"):
        super().__init__(500, description)
