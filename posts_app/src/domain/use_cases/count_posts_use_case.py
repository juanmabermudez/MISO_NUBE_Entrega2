from domain.ports.post_repository_port import PostRepositoryPort
from domain.use_cases.base_use_case import BaseUseCase


class CountPostsUseCase(BaseUseCase):
    """Use case for counting posts."""

    def __init__(self, repository: PostRepositoryPort):
        self.repository = repository

    def execute(self) -> int:
        """Count posts."""
        return self.repository.count()
