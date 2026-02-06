import uuid
from datetime import datetime
from typing import Optional

from flask import Blueprint, jsonify, request

from assembly import (
    build_count_posts_use_case,
    build_create_post_use_case,
    build_delete_post_use_case,
    build_get_post_use_case,
    build_get_posts_use_case,
    build_reset_posts_use_case,
)
from domain.models.post import Post
from errors import (
    IncompleteParams,
    InvalidExpireAtError,
    InvalidParam,
    InvalidUUIDError,
    PostNotFoundError,
)

router = Blueprint("posts", __name__)


def parse_uuid(value: str) -> str:
    """Validate UUID string."""
    try:
        uuid.UUID(value)
    except (ValueError, AttributeError, TypeError):
        raise InvalidUUIDError("Invalid UUID")
    return value


def parse_iso_datetime(value: str) -> datetime:
    """Parse ISO datetime in UTC with seconds."""
    try:
        # Handle ISO strings with Z timezone
        if isinstance(value, str):
            value_clean = value.replace("Z", "+00:00")
        else:
            value_clean = value
        parsed = datetime.fromisoformat(value_clean)
    except (ValueError, TypeError, AttributeError):
        raise InvalidExpireAtError("Invalid expireAt")
    
    # Convert to naive UTC datetime if it has timezone info
    if parsed.tzinfo is not None:
        parsed = parsed.replace(tzinfo=None)
    
    # Normalize to remove microseconds
    normalized = parsed.replace(microsecond=0)
    return normalized


def post_to_dict(post: Post) -> dict:
    """Serialize Post domain model."""
    return {
        "id": post.id,
        "routeId": post.route_id,
        "userId": post.user_id,
        "expireAt": post.expire_at.replace(microsecond=0).isoformat(),
        "createdAt": post.created_at.replace(microsecond=0).isoformat(),
    }


def handle_http_error(error: Exception):
    """Handle HTTP errors."""
    if hasattr(error, "code") and hasattr(error, "description"):
        if error.code == 400:
            return "", 400
        elif error.code == 404:
            return "", 404
        elif error.code == 412:
            return jsonify({"msg": error.description}), 412
    raise error


@router.get("/ping")
def ping():
    """Healthcheck endpoint."""
    return "pong", 200


@router.post("/reset")
def reset():
    """Reset posts database."""
    use_case = build_reset_posts_use_case()
    use_case.execute()
    return jsonify({"msg": "Todos los datos fueron eliminados"}), 200


@router.post("")
def create_post():
    """Create a new post."""
    data = request.get_json(silent=True) or {}
    route_id = data.get("routeId")
    expire_at = data.get("expireAt")
    user_id = data.get("userId")
    
    try:
        if not route_id or not expire_at or not user_id:
            raise IncompleteParams()
        
        route_id = parse_uuid(route_id)
        user_id = parse_uuid(user_id)
        expire_at_dt = parse_iso_datetime(expire_at)
        now_utc = datetime.utcnow().replace(microsecond=0)
        if expire_at_dt <= now_utc:
            raise InvalidExpireAtError("Invalid expireAt")
        
        post = Post(
            id=str(uuid.uuid4()),
            route_id=route_id,
            user_id=user_id,
            expire_at=expire_at_dt,
            created_at=datetime.utcnow().replace(microsecond=0),
        )
        use_case = build_create_post_use_case()
        created = use_case.execute(post)
        response = {
            "id": created.id,
            "userId": created.user_id,
            "createdAt": created.created_at.replace(microsecond=0).isoformat(),
        }
        return jsonify(response), 201
    except Exception as error:
        return handle_http_error(error)


@router.get("")
def list_posts():
    """List posts with optional filters."""
    expire_param = request.args.get("expire")
    route_param = request.args.get("route")
    owner_param = request.args.get("owner")

    try:
        expire_filter: Optional[bool] = None
        if expire_param is not None:
            if expire_param.lower() == "true":
                expire_filter = True
            elif expire_param.lower() == "false":
                expire_filter = False
            else:
                raise InvalidParam()

        if route_param is not None:
            route_param = parse_uuid(route_param)
        if owner_param is not None:
            owner_param = parse_uuid(owner_param)

        use_case = build_get_posts_use_case()
        posts = use_case.execute(
            expire=expire_filter,
            route_id=route_param,
            owner_id=owner_param,
            now=datetime.utcnow(),
        )
        return jsonify([post_to_dict(post) for post in posts]), 200
    except Exception as error:
        return handle_http_error(error)


@router.get("/<post_id>")
def get_post(post_id: str):
    """Get a post by ID."""
    try:
        parse_uuid(post_id)
        use_case = build_get_post_use_case()
        post = use_case.execute(post_id)
        if not post:
            raise PostNotFoundError()
        return jsonify(post_to_dict(post)), 200
    except Exception as error:
        return handle_http_error(error)


@router.delete("/<post_id>")
def delete_post(post_id: str):
    """Delete a post by ID."""
    try:
        parse_uuid(post_id)
        use_case = build_delete_post_use_case()
        try:
            use_case.execute(post_id)
        except PostNotFoundError:
            raise PostNotFoundError()
        return jsonify({"msg": "la publicación fue eliminada"}), 200
    except Exception as error:
        return handle_http_error(error)


@router.get("/count")
def count_posts():
    """Count posts."""
    use_case = build_count_posts_use_case()
    return jsonify({"count": use_case.execute()}), 200
