from flask import Flask, jsonify
from errors.errors import HttpError
from routes.users import users_blueprint
from models.user import Base
from session import engine

app = Flask(__name__)

app.register_blueprint(users_blueprint)

Base.metadata.create_all(engine)


@app.errorhandler(HttpError)
def handle_exception(err):
    """
    Handle custom HttpError exceptions and return a JSON response with the error message.
    """
    response = {
        "msg": str(err.description)
    }
    return jsonify(response), err.code


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=3001, debug=False)
