from flask import Flask, jsonify
from errors.errors import HttpError
from routes.offers import offers_blueprint
from models.offer import Base
#from session import engine

app = Flask(__name__)

app.register_blueprint(offers_blueprint)

#Base.metadata.create_all(engine)

@app.errorhandler(HttpError)
def handle_exception(err):
    """
    Handle custom HttpError exceptions and return a JSON response with the error message.
    """
    response = {
        "msg": str(err.description)
    }
    return jsonify(response), err.code
