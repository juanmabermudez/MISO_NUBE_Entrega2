from flask import Flask

from db import init_db
from entrypoints.api.routes import router


def create_app() -> Flask:
    """Create Flask application."""
    init_db()
    app = Flask(__name__)
    app.register_blueprint(router, url_prefix="/posts")
    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=80)
