from flask import Flask, jsonify
from .routes import router
from .errors.errors import HttpError


def create_app() -> Flask:
    """Create and configure Flask application."""
    app = Flask(__name__)
    app.register_blueprint(router)
    
    @app.errorhandler(HttpError)
    def handle_http_error(err):
        """Handle custom HttpError exceptions."""
        response = {"msg": str(err.description)}
        return jsonify(response), err.code
    
    return app


app = create_app()


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=3007, debug=False)
