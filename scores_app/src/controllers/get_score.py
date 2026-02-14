from ..adapters.database.score_repository import ScoreRepository
from ..errors.errors import NotFound


class GetScore:
    """
    Controller for retrieving Score information.
    """

    def __init__(self, repository: ScoreRepository):
        self.repository = repository

    def get_by_offer_id(self, offer_id: str) -> dict:
        """
        Gets a score by offer_id.
        
        Args:
            offer_id: The UUID of the offer
            
        Returns:
            Dictionary with the score information
        """
        score = self.repository.get_score_by_offer_id(offer_id)
        return {
            "id": score.id,
            "offer_id": score.offer_id,
            "score": score.score_value,
            "created_at": score.created_at.isoformat() if score.created_at else None
        }

    def get_score_value(self, offer_id: str):
        """
        Gets only the score value for an offer.
        Returns None if score doesn't exist (for RF-005 resilience).
        
        Args:
            offer_id: The UUID of the offer
            
        Returns:
            Float score value or None
        """
        return self.repository.get_score_value_by_offer_id(offer_id)
