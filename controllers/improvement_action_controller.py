from datetime import date

from flask import jsonify, request

from models import db
from models.improvement_action import ImprovementAction
from controllers.token_controller import validate_token


def get_actions_plan(plan_id):
    # Primero validamos el token
    decoded, message, status = validate_token()
    if message:
        return message, status
    actions = ImprovementAction.query.filter_by(plan_id=plan_id)
    if not actions:
        return jsonify({"actions": [], "Message": "No hay acciones registradas a dicho plan"}), 200

    action_list = []
    for action in actions:
        action_list.append({
            "id": action.id,
            "name": action.name,
            "origin": action.origin,
            "accua_recommendations": action.accua_recommendations,
            "criterios": action.criterios,
            "description": action.description,
            "objectives": action.objectives,
            "scope": action.scope,
            "priority": action.priority,
            "start_date": action.start_date,
            "end_date": action.end_date,
            "requires_funding": action.requires_funding,
            "expense_details": action.expense_details
        })

    return jsonify({"actions": action_list}), 200


def get_action_by_id(id):
    return ImprovementAction.query.filter_by(id=id).first()


def get_actions_response(id_):
    # Primero validamos el token
    decoded, message, status = validate_token()
    if message:
        return message, status

    plan = ImprovementAction.query.filter_by(id=id_).first()
    if plan:
        return jsonify({
            "success": True,
            "data": plan.to_dict()
        })
    else:
        return jsonify({
            "success": False,
            "message": "Plan no encontrado"
        }), 404




def delete_plan(id_):
    # Primero validamos el token
    decoded, message, status = validate_token(roles=[])
    if message:
        return message, status

    action = get_action_by_id(id_)
    if not action:
        return jsonify({"Error": "No existe un plan con ese identificador"}), 404
    try:
        db.session.delete(action)
        db.session.commit()
        return jsonify({"message": "Plan eliminado con exito"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"Error": "Error al eliminar un plan", "Detalle": str(e)}), 500
