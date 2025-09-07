from flask import request, jsonify
from models import db
from models.call_for_proposals import CallForProposals
from controllers.token_controller import validate_token
from datetime import date


def get_call_for_proposals_year():
    return CallForProposals.query.filter_by(status="Abierta").first()


def get_calls():

    calls = CallForProposals.query.all()
    if not calls:
        return jsonify({"calls": [], "Message": "No hay convocatorias registradas en el sistema"}), 200

    calls_list = [call.to_dict() for call in calls]

    return jsonify({"Calls_for_proposals": calls_list}), 200


def set_active_call_for_proporsal():
    decoded, message, status = validate_token(roles=[2])
    if message:
        return message, status
    data = request.get_json()
    title = data.get("title")
    start_date = data.get("start_date")
    end_date = data.get("end_date")
    description = data.get("description")

    if not title or not start_date or not end_date:
        return jsonify({"Error": "No se han proporcionado algunos de los datos obligatorios"}), 400

    call_for_proposals_existing = CallForProposals.query.filter_by(title=title, start_date=start_date,
                                                                   end_date=end_date).first()
    if call_for_proposals_existing:
        return jsonify({"Error": "Convocatoria existente"}), 409

    if start_date > end_date:
        return jsonify({"Error": "La fecha introducida de inicio debe ser menor que la de fin"}), 409
    if start_date == end_date:
        return jsonify({"Error": "La fecha introducida de inicio no debe ser igual que la de fin"}), 409

    CallForProposals.query.update({CallForProposals.status: 'Cerrada'})
    call_for_proposal = CallForProposals(title=title, start_date=start_date, end_date=end_date,
                                         description=description, status="Abierta")
    db.session.add(call_for_proposal)
    db.session.commit()
    return jsonify({"message": f"Convocatoria activa {title}"}), 200


def edit_call_for_proposals(call_id):
    decoded, message, status = validate_token(roles=[2])
    if message:
        return message, status

    call = CallForProposals.query.get(call_id)
    if not call:
        return jsonify({"Error": "Convocatoria no encontrada"}), 404

    data = request.get_json()
    title = data.get("title", call.title)
    start_date = data.get("start_date", call.start_date)
    end_date = data.get("end_date", call.end_date)
    description = data.get("description", call.description)

    if start_date > end_date:
        return jsonify({"Error": "La fecha introducida de inicio debe ser menor que la de fin"}), 409
    if start_date == end_date:
        return jsonify({"Error": "La fecha introducida de inicio no debe ser igual que la de fin"}), 409

    call.title = title
    call.start_date = start_date
    call.end_date = end_date
    call.description = description
    db.session.commit()

    return jsonify({"message": f"Convocatoria '{title}' actualizada correctamente"}), 200


def close_call_for_proposals(call_id):
    decoded, message, status = validate_token(roles=[2])
    if message:
        return message, status

    call_for_proposals = CallForProposals.query.get(call_id)
    if not call_for_proposals:
        return jsonify({"Error": "Convocatoria no encontrada"}), 404

    if call_for_proposals.status == "Cerrada":
        return jsonify({"Error": "Convocatoria ya cerrada"}), 404

    day = date.today()
    if call_for_proposals.end_date and call_for_proposals.end_date > day:
        call_for_proposals.end_date = day

    call_for_proposals.status = "Cerrada"
    db.session.commit()

    return jsonify({"message": f" La convocatoria '{call_for_proposals.title}'  ha sido cerrada "}), 200
