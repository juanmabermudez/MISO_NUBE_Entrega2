import uuid
from ..errors.errors import InvalidUUIDError

class ListOffers:
    def __init__(self, repository):
        self.repository = repository

    def execute(self, post: str | None = None, owner: str | None = None):
        if post is not None:
            self._validateUuid(post, "post")

        if owner is not None:
            self._validateUuid(owner, "owner")

        return self.repository.list(postId=post, userId=owner)

    @staticmethod
    def _validateUuid(value: str, field: str):
        try:
            uuid.UUID(str(value))
        except (ValueError, TypeError, AttributeError):
            raise InvalidUUIDError(f"Invalid {field}")
