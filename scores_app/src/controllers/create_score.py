from sqlalchemy.orm import sessionmaker
from ..adapters.database.score_repository import ScoreRepository
from ..errors.errors import BadRequest


class CreateScore:
    """
    Controller for creating new Score records.
    This is called when an offer is created (RF-004).
    """

    def __init__(self, repository: ScoreRepository):
        self.repository = repository

    def create(self, offer_id: str, offer_value: float, size: str, fragile: bool) -> dict:
        """
        Creates a new score for an offer.
        
        Args:
            offer_id: The UUID of the offer
            offer_value: The monetary value of the offer
            size: Size of the package (SMALL, MEDIUM, LARGE)
            fragile: Whether the package is fragile
            
        Returns:
            Dictionary with the created score information
        """
        # Validate inputs
        if not offer_id or not offer_id.strip():
            raise BadRequest("offer_id is required")
        if offer_value is None or offer_value < 0:
            raise BadRequest("offer_value must be a non-negative number")
        if not size or not size.strip():
            raise BadRequest("size is required")

        score = self.repository.create_score(offer_id, offer_value, size, fragile)

        return {
            "id": score.id,
            "offer_id": score.offer_id,
            "score": score.score_value,
            "created_at": score.created_at.isoformat() if score.created_at else None
        }
