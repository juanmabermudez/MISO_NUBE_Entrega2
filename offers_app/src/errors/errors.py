from werkzeug.exceptions import NotFound

class HttpError(Exception):
    def __init__(self, code: int, description: str = ""):
        self.code = code
        self.description = description
        super().__init__(description)


class IncompleteParams(HttpError):
    def __init__(self):
        super().__init__(400, "Incomplete params")


class InvalidUUIDError(HttpError):
    def __init__(self, msg="Invalid UUID"):
        super().__init__(400, msg)


class InvalidParam(HttpError):
    def __init__(self, msg="Invalid param"):
        super().__init__(400, msg)


class InvalidBusinessRule(HttpError):
    def __init__(self, msg="Invalid value"):
        super().__init__(412, msg)

class OfferNotFoundError(NotFound):
    description = "Offer not found"
 