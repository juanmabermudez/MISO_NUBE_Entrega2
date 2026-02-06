from routes_app.src.models.models import db, RouteSchema, Route
import os
import requests




routeSchema = RouteSchema()


def validate_valid_token(headers):
    #Token is not valid or expired
    #get token from headers
    
    token = headers.get('Authorization')
    host = os.environ['USERS_PATH']
    headers = {}

    if token != None:
        headers['Authorization'] = token
    else:
        return True
    
    response = requests.get(
        f'{host}/users/me',
        headers=headers
    )

    if response.status_code == 200:
        return True
    else:
        return False

def validate_token_exists(headers):
    token = headers.get('Authorization')

    if token == None:
        return False
    
    return True