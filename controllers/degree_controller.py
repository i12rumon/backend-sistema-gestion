from flask import jsonify, request

from models.degree import Degree, db
from controllers.token_controller import validate_token


def get_degrees():
    # Primero validamos el token
    decoded, message, status = validate_token(roles=[1,2,3])
    if message:
        return message, status

    degrees = Degree.query.all()
    if not degrees:
        return jsonify({"degrees": [], "Message": "No hay carreras o centros registrados en el sistema"}), 200

    degrees_list = []
    for degree in degrees:
        degrees_list.append({
            "degree_id": degree.degree_id,
            "name": degree.name,
            "type": degree.type,
        })

    return jsonify({"degrees": degrees_list}), 200


def get_id(name):
    degree = Degree.query.filter_by(name=name).first()
    return degree.degree_id if degree else None


def create_degree():
    # Primero validamos el token
    decoded, message, status = validate_token(roles=[1])
    if message:
        return message, status

    data = request.get_json()
    if not data or 'name' not in data or 'type' not in data:
        return jsonify({'Error': 'Faltan campos requeridos'}), 400
    name = data['name']
    type_ = data['type']
    # Si el id no se encuentra es porque no existe el centro o grado
    if get_id(name):
        return jsonify({"Error": "Ya existe un centro o grado registrado en el sistema con ese nombre"}), 409

    degree = Degree(name=name, type=type_)
    try:
        db.session.add(degree)
        db.session.commit()
        return jsonify({"message": "Centro o grado registrado con exito"}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"Error": "Error al registrar un titulo o centro", "Detalle": str(e)}), 500


def delete_degree(id_):
    # Primero validamos el token
    decoded, message, status = validate_token(roles=[1])
    if message:
        return message, status

    degree = get_degree(id_)
    if not degree:
        return jsonify({"Error": "No existe un titulo o centro con ese identificador"}), 404

    if degree.users and len(degree.users) > 0:
        return jsonify({"Error": "No se puede eliminar el titulo porque tiene un responsable asociado"}), 400

    try:
        db.session.delete(degree)
        db.session.commit()
        return jsonify({"message": "Centro o grado eliminado con exito"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"Error": "Error al eliminar un titulo o centro", "Detalle": str(e)}), 500


def get_degree_response(id_):
    # Primero validamos el token
    decoded, message, status = validate_token(roles=[1])
    if message:
        return message, status

    degree = Degree.query.filter_by(degree_id=id_).first()
    if degree:
        return jsonify({
            "success": True,
            "data": degree.to_dict()
        })
    else:
        return jsonify({
            "success": False,
            "message": "Centro o titulo no encontrado"
        }), 404


def get_degree(id_):
    return Degree.query.filter_by(degree_id=id_).first()


def modify_degree(degree_id):
    # Primero validamos el token
    decoded, message, status = validate_token(roles=[1])
    if message:
        return message, status

    print("Headers:", dict(request.headers))
    print("Raw data:", request.data)
    print("JSON:", request.get_json())
    data = request.get_json()
    if not data:
        return jsonify({"Error": "No se recibió la información necesaria"}), 400
    degree = Degree.query.filter_by(degree_id=degree_id).first()
    if not degree:
        return jsonify({"Error": "No se encontró un centro o titulo con ese identificador"}), 404
    try:
        if data.get('name', degree.name):
            degree.name = data.get('name', degree.name)
        if data.get('type', degree.type):
            degree.type = data.get('type', degree.type)
        db.session.commit()
        return jsonify({"message": "Centro o grado modificado con exito"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"Error": "Error al modificar un titulo o centro", "Detalle": str(e)}), 500
