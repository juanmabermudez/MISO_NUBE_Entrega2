from domain.ports.post_repository_port import PostRepositoryPort
from domain.use_cases.base_use_case import BaseUseCase


class DeletePostUseCase(BaseUseCase):
    """Use case for deleting a post."""

    def __init__(self, repository: PostRepositoryPort):
        self.repository = repository

    def execute(self, post_id: str) -> bool:
        """Delete a post by ID."""
        return self.repository.delete(post_id)
