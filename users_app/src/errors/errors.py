class HttpError(Exception):
    """
    Custom exception class for HTTP errors.
    """

    def __init__(self, description, code):
        super().__init__(description)
        self.description = description
        self.code = code
