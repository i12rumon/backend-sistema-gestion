from flask import request, jsonify

from controllers.token_controller import validate_token
from models.improvement_plans import ImprovementPlan
from models.user import User, db


def get_users():
    # Primero validamos el token
    decoded, message, status = validate_token(roles=[1])
    if message:
        return message, status

    users = User.query.all()
    if not users:
        return jsonify({"Message": "No hay usuarios en el sistema"}, 404)

    user_list = []
    for user in users:
        if user.degree:
            degree = user.degree.name
        else:
            degree = None
        if user.role:
            role = user.role.name
        else:
            role = None
        user_list.append({
            "user_id": user.user_id,
            "username": user.username,
            "name": user.name,
            "email": user.email,
            "role_id": role,
            "degree": degree
        })

    return jsonify({"users": user_list}), 200


def get_name():
    # Primero validamos el token
    decoded, message, status = validate_token()
    if message:
        return message, status

    data = request.get_json()
    if not data:
        return jsonify({"Error": "Datos JSON inválidos o no enviados"}, 400)
    email = data.get('email')
    user = User.query.filter_by(email=email).first()
    return jsonify({
        "Message": "Usuario encontrado",
        "name": user.name
    }), 200


def get_user_response(id_):
    # Primero validamos el token
    decoded, message, status = validate_token()
    if message:
        return message, status

    user = User.query.filter_by(user_id=id_).first()
    if user:
        return jsonify({
            "success": True,
            "data": user.to_dict()
        })
    else:
        return jsonify({
            "success": False,
            "message": "Usuario no encontrado"
        }), 404


def get_user_id(id_):
    return User.query.filter_by(user_id=id_).first()


def delete_user(id_):
    # Primero validamos el token
    decoded, message, status = validate_token(roles=[1])
    if message:
        return message, status

    user = get_user_id(id_)
    if not user:
        return jsonify({"Error": "No existe un usuario con ese identificador"}), 404
    improvement_plans = ImprovementPlan.query.filter_by(user_id=id_).first()
    if improvement_plans:
        return jsonify({
            "Error": "No se puede eliminar el usuario porque tiene planes de mejora asociados"
        }), 400
    try:
        db.session.delete(user)
        db.session.commit()
        return jsonify({"message": "Usuario eliminado con exito"})
    except Exception as e:
        db.session.rollback()
        print(str(e))
        return jsonify({"Error": "Error al eliminar un usuario", "Detalle": str(e)}), 500


def modify_user(user_id):
    # Primero validamos el token
    decoded, message, status = validate_token(roles=[1,2,3])
    if message:
        return message, status
    print("Headers:", dict(request.headers))
    print("Raw data:", request.data)
    print("JSON:", request.get_json())
    data = request.get_json()
    if not data:
        return jsonify({"Error": "No se recibió la información necesaria"}), 400
    user = User.query.filter_by(user_id=user_id).first()
    if not user:
        return jsonify({"Error": "No se encontró un usuario con ese identificador"}), 404
    try:
        if data.get('name', user.name):
            user.name = data.get('name', user.name)
        print(user.name)
        if data.get('username', user.username):
            user.username = data.get('username', user.username)
        print(user.username)
        degree = data.get('degree')
        print(degree)
        if degree != "":
            user.degree_id = degree
        print(degree)

        if data.get('email', user.email):
            user.email = data.get('email', user.email)
        password = data.get('password', None)
        if password is not None:
            if password.strip() != "":
                user.set_password(password)
        db.session.commit()
        return jsonify({"message": "usuario modificado con exito"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"Error": "Error al modificar un usuario", "Detalle": str(e)}), 500


def get_degree_user(user_id):
    user = get_user_id(user_id)
    return user.degree_id

def get_user():
    decoded, error_response, status_code = validate_token()
    if error_response:
        return error_response, status_code

    user_id = decoded.get('user_id')

    user = User.query.get(user_id)
    if not user:
        return jsonify({'Error': 'Usuario no encontrado'}), 404

    return jsonify({
        'user_id': user.user_id,
        'username': user.username,
        'name': user.name,
        'email': user.email,
        'degree': user.degree.name if user.degree else None,
        'role_id': user.role_id if user.role else None,
    }), 200
