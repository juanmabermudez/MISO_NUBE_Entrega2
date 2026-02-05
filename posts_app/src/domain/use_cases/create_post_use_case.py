from domain.models.post import Post
from domain.ports.post_repository_port import PostRepositoryPort
from domain.use_cases.base_use_case import BaseUseCase


class CreatePostUseCase(BaseUseCase):
    """Use case for creating a post."""

    def __init__(self, repository: PostRepositoryPort):
        self.repository = repository

    def execute(self, post: Post) -> Post:
        """Create a new post."""
        return self.repository.create(post)
