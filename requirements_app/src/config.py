import os


def get_service_url(service_name: str) -> str:
    """Get the URL for a microservice."""
    urls = {
        'posts': os.getenv('POSTS_SERVICE_URL', 'http://posts-app:3001'),
        'offers': os.getenv('OFFERS_SERVICE_URL', 'http://offers-app:3002'),
        'routes': os.getenv('ROUTES_SERVICE_URL', 'http://routes-app:3003'),
        'users': os.getenv('USERS_SERVICE_URL', 'http://users-app:3000'),
        'scores': os.getenv('SCORES_SERVICE_URL', 'http://scores-app:3006'),
    }
    return urls.get(service_name, '')


def get_default_timeout() -> int:
    """Get HTTP request timeout in seconds."""
    return int(os.getenv('SERVICE_TIMEOUT', '5'))
