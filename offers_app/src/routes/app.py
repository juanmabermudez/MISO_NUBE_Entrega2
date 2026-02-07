from flask import Flask, jsonify

from src.db import init_db
from src.routes.offers import router
from src.errors.errors import HttpError


def create_app() -> Flask:
    init_db()

    app = Flask(__name__)
    app.register_blueprint(router)

    @app.errorhandler(HttpError)
    def handle_http_error(err):
        return jsonify({"msg": str(err.description)}), err.code

    return app

if __name__ == "__main__":
    create_app().run(host="0.0.0.0", port=3003)