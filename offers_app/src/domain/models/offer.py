from dataclasses import dataclass
from datetime import datetime


@dataclass
class Offer:
    id: str
    postId: str
    userId: str
    description: str
    size: str  # LARGE|MEDIUM|SMALL
    fragile: bool
    offer: int
    createdAt: datetime
