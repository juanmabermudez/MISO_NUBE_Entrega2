import uuid
from ..errors.errors import InvalidUUIDError, OfferNotFoundError

class DeleteOffer:
    def __init__(self, repository):
        self.repository = repository

    def execute(self, offerId: str) -> None:
        try:
            uuid.UUID(str(offerId))
        except (ValueError, TypeError, AttributeError):
            raise InvalidUUIDError("Invalid UUID")

        deleted = self.repository.deleteById(str(offerId))
        if not deleted:
            raise OfferNotFoundError()
