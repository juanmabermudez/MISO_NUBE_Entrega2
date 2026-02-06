from dataclasses import dataclass
from datetime import datetime


@dataclass
class Post:
    """Domain model for a post."""

    id: str
    route_id: str
    user_id: str
    expire_at: datetime
    created_at: datetime
