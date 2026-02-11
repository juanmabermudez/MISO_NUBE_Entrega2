import os


def get_database_url() -> str:
    """Get database URL from environment."""
    return os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg2://postgres:postgres@posts-db-service:5432/posts_db",
    )
