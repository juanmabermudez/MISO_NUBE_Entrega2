from domain.ports.post_repository_port import PostRepositoryPort
from domain.use_cases.base_use_case import BaseUseCase


class GetPostUseCase(BaseUseCase):
    """Use case for getting a post by ID."""

    def __init__(self, repository: PostRepositoryPort):
        self.repository = repository

    def execute(self, post_id: str):
        """Get a post by ID."""
        return self.repository.get_by_id(post_id)
