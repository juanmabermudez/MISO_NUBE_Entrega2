class HttpError(Exception):
    code = 422
    description = "Error"

class Unauthorized(HttpError):
    code = 401
    description = "Unauthorized"

class IncompleteParams(HttpError):
    code = 400
    description = "Bad request"

class InvalidParam(HttpError):
    code = 400
    description = "Bad param"

class OfferNotFoundError(HttpError):
    code = 404
    description = "Offer does not exist"

class InvalidParamFormat(HttpError):
    code = 412
    description = "Bad request"
class ExternalError(HttpError):
    code = 422
    description = "External error"

    def __init__(self, code):
        self.code = code
