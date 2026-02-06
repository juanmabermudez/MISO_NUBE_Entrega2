from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional

from domain.models.post import Post


class PostRepositoryPort(ABC):
    """Post repository interface."""

    @abstractmethod
    def create(self, post: Post) -> Post:
        """Create a new post."""

    @abstractmethod
    def get_by_id(self, post_id: str) -> Optional[Post]:
        """Get post by ID."""

    @abstractmethod
    def get_all(
        self,
        expire: Optional[bool] = None,
        route_id: Optional[str] = None,
        owner_id: Optional[str] = None,
        now: Optional[datetime] = None,
    ) -> List[Post]:
        """Get all posts with optional filters."""

    @abstractmethod
    def delete(self, post_id: str) -> bool:
        """Delete a post by ID."""

    @abstractmethod
    def count(self) -> int:
        """Count posts."""

    @abstractmethod
    def reset(self) -> None:
        """Delete all posts."""
