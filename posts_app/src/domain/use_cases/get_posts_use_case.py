from datetime import datetime
from typing import Optional

from domain.ports.post_repository_port import PostRepositoryPort
from domain.use_cases.base_use_case import BaseUseCase


class GetPostsUseCase(BaseUseCase):
    """Use case for listing posts with filters."""

    def __init__(self, repository: PostRepositoryPort):
        self.repository = repository

    def execute(
        self,
        expire: Optional[bool] = None,
        route_id: Optional[str] = None,
        owner_id: Optional[str] = None,
        now: Optional[datetime] = None,
    ):
        """List posts with optional filters."""
        return self.repository.get_all(expire, route_id, owner_id, now)
