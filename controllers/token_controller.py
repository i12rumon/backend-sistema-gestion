import jwt
from flask import request, jsonify, current_app


def validate_token(roles=None):
    auth = request.headers.get('Authorization', None)
    if auth and auth.startswith("Bearer "):
        token = auth.split(" ")[1]
    else:
        return None, jsonify({'Error': 'Debes mandar el token'}), 401

    try:
        decoded = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=['HS256'])
        if roles is not None:
            role_user = decoded.get('role_id')
            if role_user not in roles:
                return None, jsonify({'Error': 'No tienes permiso'}), 403
        return decoded, None, None
    except jwt.ExpiredSignatureError:
        return None, jsonify({'Error': 'El token ha expirado'}), 401
    except jwt.InvalidTokenError:
        return None, jsonify({'Error': 'Token Inválido'}), 401
