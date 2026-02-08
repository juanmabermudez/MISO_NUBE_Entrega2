import os
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

@pytest.fixture(scope="session")
def database_url():
    temp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
    temp.close()

    url = f"sqlite+pysqlite:///{temp.name}"
    os.environ["DATABASE_URL"] = url
    os.environ["TESTING"] = "true"
    return url


@pytest.fixture()
def app(database_url):
    from src.routes.app import create_app

    app = create_app()
    app.config.update({"TESTING": True})
    return app


@pytest.fixture()
def client(app):
    return app.test_client()
