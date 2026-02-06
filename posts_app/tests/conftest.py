import os
import tempfile

import pytest


@pytest.fixture(scope="session")
def database_url():
    temp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
    temp.close()
    url = f"sqlite+pysqlite:///{temp.name}"
    os.environ["DATABASE_URL"] = url
    return url


@pytest.fixture()
def app(database_url):
    from entrypoints.api.app import create_app

    app = create_app()
    app.config.update({"TESTING": True})
    return app


@pytest.fixture()
def client(app):
    return app.test_client()
