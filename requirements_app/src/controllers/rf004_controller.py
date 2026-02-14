from typing import Dict, Any
from datetime import datetime
from uuid import uuid4
from ..services import OffersService, PostsService, ScoresService
from ..errors.errors import BadRequest, PreconditionFailed, NotFound, Forbidden


class CreateOfferController:
    """
    RF-004: Create Offer
    Endpoint: POST /rf004/posts/{id}/offers
    
    Creates a new offer for a publication and calculates its score.
    """

    @staticmethod
    def execute(post_id: str, payload: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        """
        Create a new offer for a post.
        
        Request body:
        {
            "description": str,
            "size": "SMALL" | "MEDIUM" | "LARGE",
            "fragile": bool,
            "offer": float
        }
        """
        # Validate required fields
        required_fields = ['description', 'size', 'fragile', 'offer']
        for field in required_fields:
            if field not in payload:
                raise BadRequest(f"{field} es requerido")

        # Get the post
        try:
            post = PostsService.get_post(post_id)
        except NotFound:
            raise NotFound()

        # Check if post is expired
        expire_at = datetime.fromisoformat(post.get('expireAt', '').replace('Z', '+00:00'))
        if expire_at <= datetime.utcnow():
            raise PreconditionFailed("La publicación ya está expirada y no se reciben más ofertas por ella.")

        # Check if user is not the post owner
        if post['userId'] == user_id:
            raise PreconditionFailed("La publicación es del mismo usuario y no se puede ofertar por ella.")

        # Create the offer
        offer_data = {
            "description": payload['description'],
            "size": payload['size'],
            "fragile": payload['fragile'],
            "offer": payload['offer'],
            "userId": user_id
        }
        
        created_offer = OffersService.create_offer(post_id, offer_data)
        offer_id = created_offer.get('id')

        # Create score for this offer
        try:
            score = ScoresService.create_score(
                offer_id=offer_id,
                offer_value=payload['offer'],
                size=payload['size'],
                fragile=payload['fragile']
            )
        except Exception:
            # If score creation fails, still return the offer (resilient)
            pass

        return {
            "id": created_offer['id'],
            "userId": created_offer['userId'],
            "createdAt": created_offer.get('createdAt'),
            "postId": post_id
        }
