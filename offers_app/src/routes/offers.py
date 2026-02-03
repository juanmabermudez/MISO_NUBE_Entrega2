from flask import Flask, jsonify, Blueprint

offers_blueprint = Blueprint('offers', __name__)

@offers_blueprint.route('/offers/ping', methods=['GET'])
def ping():
    return 'pong'