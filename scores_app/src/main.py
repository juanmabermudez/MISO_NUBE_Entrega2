from flask import Flask, jsonify
from .errors.errors import HttpError
from .routes.scores import router
from .models.score import Base
from .db import get_engine, init_db

app = Flask(__name__)

try:
    init_db()
except Exception as e:
    print(f"Warning: Could not initialize database: {e}")

app.register_blueprint(router)


@app.errorhandler(HttpError)
def handle_exception(err):
    """
    Handle custom HttpError exceptions and return a JSON response with the error message.
    """
    response = {
        "msg": str(err.description)
    }
    return jsonify(response), err.code


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({"status": "healthy"}), 200


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=3006, debug=False)
