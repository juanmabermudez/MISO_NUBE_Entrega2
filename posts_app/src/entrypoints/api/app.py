from flask import Flask, jsonify

from db import init_db
from entrypoints.api.routes import router
from errors import HttpError


def create_app() -> Flask:
    """Create Flask application."""
    init_db()
    app = Flask(__name__)
    app.register_blueprint(router, url_prefix="/posts")
    
    @app.errorhandler(HttpError)
    def handle_http_error(err):
        """Handle custom HttpError exceptions."""
        response = {"msg": str(err.description)}
        return jsonify(response), err.code
    
    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3001)
