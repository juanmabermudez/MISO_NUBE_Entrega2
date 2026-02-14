from typing import Dict, Any, List
from datetime import datetime
from ..services import PostsService, OffersService, ScoresService, RoutesService
from ..errors.errors import NotFound, Forbidden


class GetPublicationController:
    """
    RF-005: Get Publication with Offers sorted by Score
    Endpoint: GET /rf005/posts/{id}
    
    Retrieves a publication with all its offers sorted by score (descending).
    """

    @staticmethod
    def execute(post_id: str, user_id: str) -> Dict[str, Any]:
        """
        Get a publication with offers sorted by score.
        
        Returns:
        {
            "id": str,
            "expireAt": str,
            "route": {...},
            "plannedStartDate": str,
            "plannedEndDate": str,
            "createdAt": str,
            "offers": [
                {
                    "id": str,
                    "userId": str,
                    "description": str,
                    "size": str,
                    "fragile": bool,
                    "offer": float,
                    "score": float or null,
                    "createdAt": str
                }
            ]
        }
        """
        # Get the post
        try:
            post = PostsService.get_post(post_id)
        except NotFound:
            raise NotFound()

        # Verify user is the owner
        if post.get('userId') != user_id:
            raise Forbidden("El usuario no tiene permiso para ver el contenido de esta publicación.")

        # Get route details
        route_id = post.get('routeId')
        route_data = RoutesService.get_route(route_id) if route_id else {}

        # Get offers for this post
        offers = OffersService.get_post_offers(post_id)
        
        # If offers retrieval failed, handle gracefully
        if offers is None:
            offers = []

        # Enrich offers with scores
        enriched_offers = []
        for offer in offers:
            offer_id = offer.get('id')
            score_value = ScoresService.get_score_value(offer_id)
            
            enriched_offer = {
                "id": offer.get('id'),
                "userId": offer.get('userId'),
                "description": offer.get('description'),
                "size": offer.get('size'),
                "fragile": offer.get('fragile'),
                "offer": offer.get('offer'),
                "score": score_value,  # This can be None if service is unavailable
                "createdAt": offer.get('createdAt')
            }
            enriched_offers.append(enriched_offer)

        # Sort by score (descending), handling None values
        sorted_offers = sorted(
            enriched_offers,
            key=lambda x: (x['score'] is None, -x['score'] if x['score'] is not None else 0)
        )

        return {
            "id": post.get('id'),
            "expireAt": post.get('expireAt'),
            "route": route_data,
            "plannedStartDate": route_data.get('plannedStartDate'),
            "plannedEndDate": route_data.get('plannedEndDate'),
            "createdAt": post.get('createdAt'),
            "offers": sorted_offers
        }
