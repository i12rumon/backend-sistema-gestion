from os import access

import jwt
import datetime
from flask import request, jsonify, current_app
from jwt import ExpiredSignatureError, InvalidTokenError

from controllers.token_controller import validate_token
from models.user import User, db


def register_user():
    # Primero validamos el token
    decoded, message, status = validate_token(roles=[1])
    if message:
        return message, status
    data = request.get_json()
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    username = data.get('username')
    degree = data.get('degree')
    if not email or not password or not name or not username or not degree:
        return jsonify({"Error": "Nombre,nombre de usuario, email,contraseña y grado o título son obligatorios"}), 400

    # No puede haber dos usuarios con el mismo username en la aplicacion
    if User.query.filter_by(username=username).first():
        return jsonify({"Error": "Username ya registrado"}), 400
    # No puede haber dos usuarios con el mismo email en la aplicacion
    if User.query.filter_by(email=email).first():
        return jsonify({"Error": "Email ya registrado"}), 400

    # No puede haber dos usuarios o más con el mismo título asignado
    if User.query.filter_by(degree_id=degree).first():
        return jsonify({"Error": "Ya hay un responsable de ese título"}), 400

    user = User(name=name, email=email, username=username, role_id=3, degree_id=degree)
    user.set_password(password)

    try:
        db.session.add(user)
        db.session.commit()
        return jsonify({"message": "Usuario registrado correctamente"}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"Error": "Error al registrar usuario", "Detalle": str(e)}), 500


def login_user():
    data = request.get_json()
    if not data:
        return jsonify({"Error": "Datos JSON inválidos o no enviados"}), 400

    username = data.get('username')
    password = data.get('password')
    if not username or not password:
        return jsonify({"Error": "Faltan nombre de usuario o contraseña"}), 400

    user = User.query.filter_by(username=username).first()

    if user and user.check_password(password):
        access_token = jwt.encode({
            'user_id': user.user_id,
            'role_id': user.role_id,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=1),
        }, current_app.config['SECRET_KEY'], algorithm='HS256')

        refresh_token = jwt.encode({
            'user_id': user.user_id,
            'role_id': user.role_id,
            'type': 'refresh',
            'exp': datetime.datetime.utcnow() + datetime.timedelta(days=7),
        }, current_app.config['SECRET_KEY'], algorithm='HS256')

        return jsonify({
            "Message": "Inicio de sesión correcto",
            "access_token": access_token,
            "refresh_token": refresh_token,
            "role": user.role_id,
            "user_id": user.user_id,
        }), 200

    if user is None:
        return jsonify({"Error": "El nombre de usuario no existe en el sistema"}), 400
    else:
        # Si usuario existe, pero contraseña es incorrecta
        return jsonify({"Error": "Contraseña incorrecta"}), 400


def refresh_access_token():
    auth_header = request.headers.get('Authorization')
    if not auth_header:
        return jsonify({"Error": "Falta el token"}), 401

    token = auth_header.split(" ")[1]

    try:
        payload = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=['HS256'])

        if payload.get('type') != 'refresh':
            return jsonify({"Error": "Token no válido para refrescar"}), 403

        new_access_token = jwt.encode({
            'user_id': payload['user_id'],
            'role_id': payload.get('role_id'),
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=1)
        }, current_app.config['SECRET_KEY'], algorithm='HS256')

        new_refresh_token = jwt.encode({
            'user_id': payload['user_id'],
            'role_id': payload.get('role_id'),
            'type': 'refresh',
            'exp': datetime.datetime.utcnow() + datetime.timedelta(days=7)
        }, current_app.config['SECRET_KEY'], algorithm='HS256')

        return jsonify({
            "access_token": new_access_token,
            "refresh_token": new_refresh_token
        }),200

    except ExpiredSignatureError:
        print("Refresh token expirado")
        return jsonify({"Error": "Refresh token expirado"}), 401
    except InvalidTokenError:
        print("Token inválido")
        return jsonify({"Error": "Token inválido"}), 401