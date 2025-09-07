from flask import jsonify, request

from controllers.token_controller import validate_token
from models.academic_year import AcademicYear, db


def get_active_academic_year():
    return AcademicYear.query.filter_by(is_active=True).first()


def get_academic_years():
    # Primero validamos el token
    decoded, message, status = validate_token(roles=[1,2])
    if message:
        return message, status
    academic_years = AcademicYear.query.all()
    if not academic_years:
        return jsonify({"academic_years": [], "Message": "No hay años registrados en el sistema"}), 200

    years_list = []
    for year in academic_years:
        years_list.append({
            "id": year.id,
            "year": year.year,
            "is_active": year.is_active,
        })

    return jsonify({"academic_years": years_list}), 200


def set_active_academic_year():
    # Primero validamos el token
    decoded, message, status = validate_token(roles=[1])
    if message:
        return message, status
    data = request.get_json()
    year = data.get("year")

    if not year:
        return jsonify({"Error": "Año académico no proporcionado"}), 400

    academic_year_exist = AcademicYear.query.filter_by(year=year).first()
    if academic_year_exist:
        return jsonify({"Error": "Año académico existente"}), 409

    year1 = int(year[0:4])
    year2 = int(year[5:9])
    if year1 > year2:
        return jsonify({"Error": "El primer año introducido debe ser menor que el segundo número"}), 409
    if year1 == year2:
        return jsonify({"Error": "El primer año introducido no puede ser igual que el segundo número"}), 409
    if year1+1 != year2:
        return jsonify({"Error": "La diferencia de los dos años introducidos debe ser de un año"}), 409

    AcademicYear.query.update({AcademicYear.is_active: False})
    academic_year = AcademicYear(year=year, is_active=True)
    db.session.add(academic_year)
    db.session.commit()
    return jsonify({"message": f"Año académico activo {year}"}), 200
