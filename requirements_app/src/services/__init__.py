import requests
from datetime import datetime
 from typing import Optional, Dict, Any
from ..config import get_service_url, get_default_timeout
from ..errors.errors import ServiceUnavailable, NotFound, BadRequest


class RoutesService:
    """Client for Routes API."""

    @staticmethod
    def get_or_create_route(route_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get or create a route from routes_app.
        
        Route data format:
        {
            "flightId": str,
            "origin": {"airportCode": str, "country": str},
            "destiny": {"airportCode": str, "country": str},
            "bagCost": float,
            "plannedStartDate": str (ISO),
            "plannedEndDate": str (ISO)
        }
        """
        try:
            url = f"{get_service_url('routes')}/routes"
            timeout = get_default_timeout()
            response = requests.post(url, json=route_data, timeout=timeout)
            
            if response.status_code == 201:
                return response.json()['data']
            elif response.status_code == 400:
                raise BadRequest(response.json().get('msg', 'Invalid route data'))
            else:
                raise ServiceUnavailable("Routes service temporarily unavailable")
        except requests.exceptions.RequestException:
            raise ServiceUnavailable("El servicio está temporalmente fuera de servicio.")

    @staticmethod
    def get_route(route_id: str) -> Dict[str, Any]:
        """Get a route by ID."""
        try:
            url = f"{get_service_url('routes')}/routes/{route_id}"
            timeout = get_default_timeout()
            response = requests.get(url, timeout=timeout)
            
            if response.status_code == 200:
                return response.json()['data']
            elif response.status_code == 404:
                raise NotFound(f"Route {route_id} not found")
            else:
                raise ServiceUnavailable("Routes service temporarily unavailable")
        except requests.exceptions.RequestException:
            raise ServiceUnavailable("El servicio está temporalmente fuera de servicio.")


class PostsService:
    """Client for Posts API."""

    @staticmethod
    def create_post(post_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new post."""
        try:
            url = f"{get_service_url('posts')}/posts"
            timeout = get_default_timeout()
            response = requests.post(url, json=post_data, timeout=timeout)
            
            if response.status_code == 201:
                return response.json()
            elif response.status_code == 412:
                raise BadRequest(response.json().get('msg', 'Post creation failed'))
            else:
                raise ServiceUnavailable("Posts service temporarily unavailable")
        except requests.exceptions.RequestException:
            raise ServiceUnavailable("El servicio está temporalmente fuera de servicio.")

    @staticmethod
    def get_post(post_id: str) -> Dict[str, Any]:
        """Get a post by ID."""
        try:
            url = f"{get_service_url('posts')}/posts/{post_id}"
            timeout = get_default_timeout()
            response = requests.get(url, timeout=timeout)
            
            if response.status_code == 200:
                return response.json()['data']
            elif response.status_code == 404:
                raise NotFound(f"Post {post_id} not found")
            else:
                raise ServiceUnavailable("Posts service temporarily unavailable")
        except requests.exceptions.RequestException:
            raise ServiceUnavailable("El servicio está temporalmente fuera de servicio.")


class OffersService:
    """Client for Offers API."""

    @staticmethod
    def create_offer(post_id: str, offer_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new offer for a post."""
        try:
            url = f"{get_service_url('offers')}/offers"
            payload = {**offer_data, "postId": post_id}
            timeout = get_default_timeout()
            response = requests.post(url, json=payload, timeout=timeout)
            
            if response.status_code == 201:
                return response.json()['data']
            elif response.status_code == 412:
                raise BadRequest(response.json().get('msg', 'Offer creation failed'))
            else:
                raise ServiceUnavailable("Offers service temporarily unavailable")
        except requests.exceptions.RequestException:
            raise ServiceUnavailable("El servicio está temporalmente fuera de servicio.")

    @staticmethod
    def get_post_offers(post_id: str) -> list:
        """Get all offers for a post."""
        try:
            url = f"{get_service_url('offers')}/offers?postId={post_id}"
            timeout = get_default_timeout()
            response = requests.get(url, timeout=timeout)
            
            if response.status_code == 200:
                return response.json().get('data', [])
            else:
                return []
        except requests.exceptions.RequestException:
            return None  # Return None for resilience in RF-005


class ScoresService:
    """Client for Scores API."""

    @staticmethod
    def create_score(offer_id: str, offer_value: float, size: str, fragile: bool) -> Dict[str, Any]:
        """Create a score for an offer."""
        try:
            url = f"{get_service_url('scores')}/scores"
            payload = {
                "offer_id": offer_id,
                "offer_value": offer_value,
                "size": size,
                "fragile": fragile
            }
            timeout = get_default_timeout()
            response = requests.post(url, json=payload, timeout=timeout)
            
            if response.status_code == 201:
                return response.json()['data']
            else:
                raise ServiceUnavailable("Scores service temporarily unavailable")
        except requests.exceptions.RequestException:
            raise ServiceUnavailable("El servicio está temporalmente fuera de servicio.")

    @staticmethod
    def get_score_value(offer_id: str) -> Optional[float]:
        """Get score value for an offer. Returns None if unavailable (resilient for RF-005)."""
        try:
            url = f"{get_service_url('scores')}/scores/offer/{offer_id}/value"
            timeout = get_default_timeout()
            response = requests.get(url, timeout=timeout)
            
            if response.status_code == 200:
                data = response.json().get('data', {})
                return data.get('score')
            else:
                return None
        except requests.exceptions.RequestException:
            return None
