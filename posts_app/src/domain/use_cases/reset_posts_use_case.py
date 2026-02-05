from domain.ports.post_repository_port import PostRepositoryPort
from domain.use_cases.base_use_case import BaseUseCase


class ResetPostsUseCase(BaseUseCase):
    """Use case for resetting posts."""

    def __init__(self, repository: PostRepositoryPort):
        self.repository = repository

    def execute(self) -> None:
        """Delete all posts."""
        self.repository.reset()
