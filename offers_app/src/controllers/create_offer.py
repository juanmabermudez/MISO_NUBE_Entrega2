import uuid
from datetime import datetime

from ..adapters.database.offer_repository import OfferRepository
from ..domain.models.offer import Offer
from ..errors.errors import IncompleteParams, InvalidBusinessRule, InvalidParam, InvalidUUIDError
from ..models.offer import ALLOWED_SIZES


class CreateOffer:
    def __init__(self, repository: OfferRepository):
        self.repository = repository

    def execute(self, offer_data: dict) -> Offer:
        if not isinstance(offer_data, dict):
            raise InvalidParam("Invalid body")

        required = ["postId", "userId", "description", "size", "fragile", "offer"]
        if any(k not in offer_data for k in required):
            raise IncompleteParams()

        postId = self._parse_uuid(offer_data.get("postId"), "postId")
        userId = self._parse_uuid(offer_data.get("userId"), "userId")

        description = offer_data.get("description")
        if not isinstance(description, str) or not description.strip():
            raise InvalidParam("Invalid description")

        size = offer_data.get("size")
        if not isinstance(size, str):
            raise InvalidParam("Invalid size")

        fragile = offer_data.get("fragile")
        if not isinstance(fragile, bool):
            raise InvalidParam("Invalid fragile")

        offer_value = offer_data.get("offer")
        if not isinstance(offer_value, int):
            raise InvalidParam("Invalid offer")
        if size not in ALLOWED_SIZES:
            raise InvalidBusinessRule("El tamaño del paquete no es válido")

        if offer_value < 0:
            raise InvalidBusinessRule("La oferta no puede ser negativa")

        now = datetime.utcnow().replace(microsecond=0)
        offer = Offer(
            id=str(uuid.uuid4()),
            postId=postId,
            userId=userId,
            description=description.strip(),
            size=size,
            fragile=fragile,
            offer=offer_value,
            createdAt=now,
        )

        return self.repository.create(offer)

    @staticmethod
    def _parse_uuid(value: str, field: str) -> str:
        try:
            uuid.UUID(str(value))
            return str(value)
        except (ValueError, TypeError, AttributeError):
            raise InvalidUUIDError(f"Invalid {field}")
