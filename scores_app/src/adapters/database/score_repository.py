from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import IntegrityError
from uuid import uuid4
from ..models.score import Score
from ..errors.errors import BadRequest, NotFound


class ScoreRepository:
    """
    Repository for managing Score entities in the database.
    Follows the repository pattern for data access abstraction.
    """

    def __init__(self, session_factory: sessionmaker):
        self.session_factory = session_factory

    def create_score(self, offer_id: str, offer_value: float, size: str, fragile: bool) -> Score:
        """
        Creates a new Score record for an offer.
        
        Algorithm for score calculation:
        - Base score = offer_value * 10
        - Size multiplier: SMALL=1.0, MEDIUM=1.5, LARGE=2.0
        - Fragile penalty: -5 if fragile, 0 otherwise
        - Final Score = (Base score * Size multiplier) - Fragile penalty
        """
        # Validate size
        valid_sizes = ["SMALL", "MEDIUM", "LARGE"]
        if size.upper() not in valid_sizes:
            raise BadRequest(f"Invalid size. Must be one of: {', '.join(valid_sizes)}")

        # Calculate score
        size_upper = size.upper()
        size_multipliers = {"SMALL": 1.0, "MEDIUM": 1.5, "LARGE": 2.0}
        fragile_penalty = 5 if fragile else 0
        
        base_score = offer_value * 10
        score_value = (base_score * size_multipliers[size_upper]) - fragile_penalty

        score = Score(
            id=str(uuid4()),
            offer_id=offer_id,
            offer_value=offer_value,
            size=size_upper,
            fragile=1 if fragile else 0,
            score_value=score_value
        )

        session = self.session_factory()
        try:
            session.add(score)
            session.commit()
            session.refresh(score)
            return score
        except IntegrityError as e:
            session.rollback()
            raise BadRequest(f"Score for offer {offer_id} already exists")
        except Exception as e:
            session.rollback()
            raise Exception(f"Error creating score: {str(e)}")
        finally:
            session.close()

    def get_score_by_offer_id(self, offer_id: str) -> Score:
        """
        Retrieves a Score by offer_id.
        """
        session = self.session_factory()
        try:
            score = session.query(Score).filter(Score.offer_id == offer_id).first()
            if not score:
                raise NotFound(f"Score not found for offer {offer_id}")
            return score
        except NotFound:
            raise
        except Exception as e:
            raise Exception(f"Error getting score: {str(e)}")
        finally:
            session.close()

    def get_score_by_id(self, score_id: str) -> Score:
        """
        Retrieves a Score by id.
        """
        session = self.session_factory()
        try:
            score = session.query(Score).filter(Score.id == score_id).first()
            if not score:
                raise NotFound(f"Score not found with id {score_id}")
            return score
        except NotFound:
            raise
        except Exception as e:
            raise Exception(f"Error getting score: {str(e)}")
        finally:
            session.close()

    def get_score_value_by_offer_id(self, offer_id: str) -> float:
        """
        Retrieves only the score value for an offer.
        Returns None if score doesn't exist (resilience for RF-005).
        """
        session = self.session_factory()
        try:
            score = session.query(Score).filter(Score.offer_id == offer_id).first()
            if not score:
                return None
            return score.score_value
        except Exception:
            return None
        finally:
            session.close()

    def delete_score(self, score_id: str):
        """
        Deletes a Score by id.
        """
        session = self.session_factory()
        try:
            score = session.query(Score).filter(Score.id == score_id).first()
            if not score:
                raise NotFound(f"Score not found with id {score_id}")
            session.delete(score)
            session.commit()
        except NotFound:
            raise
        except Exception as e:
            session.rollback()
            raise Exception(f"Error deleting score: {str(e)}")
        finally:
            session.close()

    def reset_scores(self):
        """
        Deletes all scores (for testing purposes).
        """
        session = self.session_factory()
        try:
            session.query(Score).delete()
            session.commit()
        except Exception as e:
            session.rollback()
            raise Exception(f"Error resetting scores: {str(e)}")
        finally:
            session.close()
