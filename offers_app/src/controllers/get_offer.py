import uuid
from ..adapters.database.offer_repository import OfferRepository
from ..errors.errors import InvalidUUIDError, OfferNotFoundError


class GetOffer:
    def __init__(self, repository: OfferRepository):
        self.repository = repository

    def execute(self, offerId: str):
        try:
            uuid.UUID(str(offerId))
        except (ValueError, TypeError, AttributeError):
            raise InvalidUUIDError("Invalid UUID")

        offer = self.repository.getById(str(offerId))
        if not offer:
            raise OfferNotFoundError()

        return offer
