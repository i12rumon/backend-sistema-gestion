import io
import locale
from flask import jsonify, request, send_file
from datetime import date
from controllers.call_for_proposals_controller import get_call_for_proposals_year
from controllers.token_controller import validate_token
from models import db
from models.financing_requests import FinancingRequest


def create_financing_request(plan_id):
    # Primero validamos el token
    decoded, message, status = validate_token(roles=[3])
    if message:
        return message, status

    data = request.get_json()
    if not data or 'detailsFinancing' not in data or 'estimatedDate' not in data or 'solicitedAmount' not in data or 'user_id' not in data:
        return jsonify({'Error': 'Faltan campos requeridos'}), 400

    details_financing = data['detailsFinancing']
    estimated_date = data['estimatedDate']
    solicited_amount = data['solicitedAmount']
    user_id = data['user_id']
    action_id = data['action_id']

    # Si no se encuentra una convocatoria, lanza error
    call_for_proposals = get_call_for_proposals_year()
    if call_for_proposals is None:
        return jsonify({"Error": "No hay ninguna convocatoria abierta actualmente."}), 409

    existing_request = FinancingRequest.query.filter_by(plan_id=plan_id, action_id=action_id).first()
    if existing_request:
        return jsonify({"Error": "Ya existe una solicitud de financiación para esta acción."}), 409

    financing_request = FinancingRequest(
        user_id=user_id,
        plan_id=plan_id,
        action_id=action_id,
        estimated_date=estimated_date,
        solicited_amount=solicited_amount,
        call_for_proposal_id=call_for_proposals.id,
        details_financing=details_financing,
        status="Pendiente"
    )

    try:
        db.session.add(financing_request)
        db.session.commit()
        return jsonify({"message": "Solicitud de financiación registrado con exito"}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"Error": "Error al registrar la solicitud de financiación", "Detalle": str(e)}), 500


def get_financing_requests():
    # Primero validamos el token
    decoded, message, status = validate_token(roles=[2,3])
    if message:
        return message, status

    try:
        filters = request.args.to_dict()

        query = FinancingRequest.query

        for key, value in filters.items():
            if key in ['user_id', 'plan_id', 'call_for_proposal_id']:
                query = query.filter(getattr(FinancingRequest, key) == int(value))
            elif key == 'status':
                query = query.filter(FinancingRequest.status == value)
            elif key == 'start_date':
                query = query.filter(FinancingRequest.estimated_date >= value)
            elif key == 'end_date':
                query = query.filter(FinancingRequest.estimated_date <= value)

        financing_requests = query.all()

        return jsonify({
            'requests': [fr.to_dict() for fr in financing_requests],
        }), 200

    except ValueError:
        return jsonify({
            'error': 'Parámetros de filtro inválidos'
        }), 400
    except Exception as e:
        return jsonify({
            'error': str(e)
        }), 500


def get_financing_request_user():
    decoded, message, status = validate_token(roles=[3,2])
    if message:
        return message, status

    requests = FinancingRequest.query.filter_by(user_id=decoded.get('user_id')).all()

    if not requests:
        return jsonify({"requests": [], "Message": "No hay planes registrados en el sistema"}), 200

    financing_request_list = []
    for request in requests:
        financing_request_list.append({
            "id": request.id,
            "user_id": request.user_id,
            "user": request.user.name,
            "plan_id": request.plan_id,
            "plan_title": request.improvement_plan.name if request.improvement_plan else None,
            "action_id": request.action_id,
            "action": request.action.name,
            "call_for_proposals_id": request.call_for_proposal_id,
            "call_for_proposals": request.call_for_proposal.title,
            "details_financing": request.details_financing,
            "estimated_date": request.estimated_date.strftime('%#d de %B de %Y'),
            "solicited_amount": request.solicited_amount,
            "status": request.status
        })

    return jsonify({"requests": financing_request_list}), 200


def status_financing_requests(financing_id, action):
    # Primero validamos el token
    decoded, message, status = validate_token(roles=[2])
    if message:
        return message, status

    financing_request = FinancingRequest.query.filter_by(id=financing_id).first()
    if not financing_request:
        return jsonify({"Error": "No se encontró una solicitud de financiación con ese identificador"}), 404
    if not financing_request.status == 'Pendiente':
        return jsonify({"Error": "La solicitud de financiación no se encuentra pendiente"}), 400

    if action == 'approve':
        new_status = 'Aprobada'
        success_message = "Se ha aprobado la solicitud de financiación con éxito"
    elif action == 'decline':
        new_status = 'Rechazada'
        success_message = "Se ha rechazado la solicitud de financiación con éxito"
    else:
        return jsonify({"Error": "Acción no válida"}), 400

    try:
        financing_request.status = new_status
        db.session.commit()
        return jsonify({"message": success_message}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"Error": f"Error al procesar la solicitud de financiación", "Detalle": str(e)}), 500


def upload_financing_pdf(financing_id):
    decoded, message, status_code = validate_token(roles=[3])
    if message:
        return message, status_code
    financing_request = FinancingRequest.query.filter_by(id=financing_id).first()
    if not financing_request:
        return jsonify({"Error": "No se encontró la solicitud de financiación"}), 404

    if financing_request.payment_receipt:
        return jsonify({"Error": "Ya hay un justificante de gasto adjunto a la solicitud de financiación"}), 400

    if 'paymentReceipt' not in request.files:
        return jsonify({"Error": "No se proporcionó ningún archivo PDF"}), 400

    pdf_file = request.files['paymentReceipt']

    if pdf_file.filename == '':
        return jsonify({"Error": "No se seleccionó ningún archivo"}), 400

    if not pdf_file.filename.lower().endswith('.pdf'):
        return jsonify({"Error": "El archivo debe ser un PDF"}), 400

    try:
        pdf_content = pdf_file.read()

        financing_request.payment_receipt = pdf_content
        financing_request.payment_receipt_filename = pdf_file.filename
        financing_request.payment_receipt_type = pdf_file.content_type

        db.session.commit()

        return jsonify({
            "message": "Justificante de pago guardado exitosamente",
            "filename": pdf_file.filename
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"Error": "Error al guardar el PDF", "Detalle": str(e)}), 500


def download_financing_pdf(financing_id):
    decoded, message, status_code = validate_token(roles=[2,3])
    if message:
        return message, status_code

    # Buscar la solicitud
    financing_request = FinancingRequest.query.filter_by(id=financing_id).first()
    if not financing_request:
        return jsonify({"Error": "No se encontró la solicitud de financiación"}), 404

    # Verificar que existe un PDF
    if not financing_request.payment_receipt:
        return jsonify({"Error": "No hay PDF asociado a esta solicitud"}), 404

    try:
        # Crear un objeto BytesIO con el contenido del PDF
        pdf_io = io.BytesIO(financing_request.payment_receipt)

        # Enviar el archivo como respuesta
        return send_file(
            pdf_io,
            as_attachment=True,
            download_name=financing_request.payment_receipt_filename or f"financing_{financing_id}.pdf",
            mimetype=financing_request.payment_receipt_type or 'application/pdf'
        )

    except Exception as e:
        return jsonify({"Error": "Error al descargar el PDF", "Detalle": str(e)}), 500
