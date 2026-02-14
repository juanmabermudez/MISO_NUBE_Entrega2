from .controllers.create_score import CreateScore
from .controllers.get_score import GetScore
from .adapters.database.score_repository import ScoreRepository
from .db import get_session_factory


def build_create_score_controller() -> CreateScore:
    repo = ScoreRepository(get_session_factory())
    return CreateScore(repo)


def build_get_score_controller() -> GetScore:
    repo = ScoreRepository(get_session_factory())
    return GetScore(repo)
