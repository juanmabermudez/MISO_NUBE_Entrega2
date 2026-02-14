from sqlalchemy import Column, String, Integer, Float, DateTime
from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()


class Score(Base):
    """
    Represents a Score (utilidad) for an offer.
    
    The score is calculated based on the characteristics of the offer:
    - size (SMALL, MEDIUM, LARGE): affects storage space and risk
    - fragile (boolean): whether the package is fragile
    - weight estimation: inferred from size
    - offer value: how much the user is willing to pay
    
    Algorithm:
    Base score = (offer_value * 10)
    Size multiplier: SMALL=1.0, MEDIUM=1.5, LARGE=2.0
    Fragile penalty: -5 if fragile
    Final Score = Base score * Size multiplier - Fragile penalty
    """
    __tablename__ = "scores"

    id = Column(String(36), primary_key=True, index=True)
    offer_id = Column(String(36), unique=True, index=True, nullable=False)
    offer_value = Column(Float, nullable=False)
    size = Column(String(10), nullable=False)  # SMALL, MEDIUM, LARGE
    fragile = Column(Integer, nullable=False)  # 0 or 1 (boolean)
    score_value = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<Score(id={self.id}, offer_id={self.offer_id}, score_value={self.score_value})>"

    def to_dict(self):
        return {
            "id": self.id,
            "offer_id": self.offer_id,
            "offer_value": self.offer_value,
            "size": self.size,
            "fragile": bool(self.fragile),
            "score": self.score_value,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
