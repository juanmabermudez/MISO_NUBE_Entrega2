from datetime import datetime
from typing import List, Optional

from sqlalchemy import DateTime, String, delete, func, select
from sqlalchemy.orm import Mapped, mapped_column

from db import Base, get_session_factory
from domain.models.post import Post
from domain.ports.post_repository_port import PostRepositoryPort
from errors import PostNotFoundError


class PostEntity(Base):
    """SQLAlchemy entity for posts."""

    __tablename__ = "posts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    route_id: Mapped[str] = mapped_column(String(36), nullable=False)
    user_id: Mapped[str] = mapped_column(String(36), nullable=False)
    expire_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    def to_domain(self) -> Post:
        """Convert entity to domain model."""
        return Post(
            id=self.id,
            route_id=self.route_id,
            user_id=self.user_id,
            expire_at=self.expire_at,
            created_at=self.created_at,
        )


class SqlAlchemyPostRepositoryAdapter(PostRepositoryPort):
    """SQLAlchemy implementation of post repository."""

    def __init__(self):
        self.session_factory = get_session_factory()

    def create(self, post: Post) -> Post:
        """Create a new post."""
        with self.session_factory() as session:
            entity = PostEntity(
                id=post.id,
                route_id=post.route_id,
                user_id=post.user_id,
                expire_at=post.expire_at,
                created_at=post.created_at,
            )
            session.add(entity)
            session.commit()
            return entity.to_domain()

    def get_by_id(self, post_id: str) -> Optional[Post]:
        """Get post by ID."""
        with self.session_factory() as session:
            stmt = select(PostEntity).where(PostEntity.id == post_id)
            result = session.execute(stmt).scalar_one_or_none()
            return result.to_domain() if result else None

    def get_all(
        self,
        expire: Optional[bool] = None,
        route_id: Optional[str] = None,
        owner_id: Optional[str] = None,
        now: Optional[datetime] = None,
    ) -> List[Post]:
        """Get all posts with optional filters."""
        now = now or datetime.utcnow()
        with self.session_factory() as session:
            stmt = select(PostEntity)
            if expire is not None:
                if expire:
                    stmt = stmt.where(PostEntity.expire_at < now)
                else:
                    stmt = stmt.where(PostEntity.expire_at >= now)
            if route_id:
                stmt = stmt.where(PostEntity.route_id == route_id)
            if owner_id:
                stmt = stmt.where(PostEntity.user_id == owner_id)
            result = session.execute(stmt).scalars().all()
            return [row.to_domain() for row in result]

    def delete(self, post_id: str) -> bool:
        """Delete a post by ID."""
        with self.session_factory() as session:
            stmt = select(PostEntity).where(PostEntity.id == post_id)
            entity = session.execute(stmt).scalar_one_or_none()
            if not entity:
                raise PostNotFoundError(f"Post with id {post_id} not found")
            session.delete(entity)
            session.commit()
            return True

    def count(self) -> int:
        """Count posts."""
        with self.session_factory() as session:
            stmt = select(func.count()).select_from(PostEntity)
            return session.execute(stmt).scalar_one()

    def reset(self) -> None:
        """Delete all posts."""
        with self.session_factory() as session:
            session.execute(delete(PostEntity))
            session.commit()
