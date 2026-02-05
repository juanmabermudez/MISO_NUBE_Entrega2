from adapters.sqlalchemy.post_repository_adapter import SqlAlchemyPostRepositoryAdapter
from domain.use_cases.count_posts_use_case import CountPostsUseCase
from domain.use_cases.create_post_use_case import CreatePostUseCase
from domain.use_cases.delete_post_use_case import DeletePostUseCase
from domain.use_cases.get_post_use_case import GetPostUseCase
from domain.use_cases.get_posts_use_case import GetPostsUseCase
from domain.use_cases.reset_posts_use_case import ResetPostsUseCase

repository = SqlAlchemyPostRepositoryAdapter()


def build_create_post_use_case() -> CreatePostUseCase:
    """Build create post use case."""
    return CreatePostUseCase(repository)


def build_get_post_use_case() -> GetPostUseCase:
    """Build get post use case."""
    return GetPostUseCase(repository)


def build_get_posts_use_case() -> GetPostsUseCase:
    """Build get posts use case."""
    return GetPostsUseCase(repository)


def build_delete_post_use_case() -> DeletePostUseCase:
    """Build delete post use case."""
    return DeletePostUseCase(repository)


def build_count_posts_use_case() -> CountPostsUseCase:
    """Build count posts use case."""
    return CountPostsUseCase(repository)


def build_reset_posts_use_case() -> ResetPostsUseCase:
    """Build reset posts use case."""
    return ResetPostsUseCase(repository)
