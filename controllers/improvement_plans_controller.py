import json
import locale
from datetime import date
from flask import request
from sqlalchemy import desc

from models import db
from models.improvement_action import ImprovementAction
from models.improvement_plans import ImprovementPlan
from controllers.token_controller import validate_token
from controllers.users_controller import get_degree_user
from models.indicators import Indicators
from controllers.academic_year_controller import get_active_academic_year
from models.user import User
from flask import jsonify, send_file
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
import io

locale.setlocale(locale.LC_TIME, 'Spanish_Spain')
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_PATH = os.path.join(BASE_DIR, "..", "templates_pdf", "Plan de Mejora Centro plantilla.pdf")
TEMPLATE_PATH = os.path.abspath(TEMPLATE_PATH)  # normaliza


def get_plans():
    plans = ImprovementPlan.query.all()
    if not plans:
        return jsonify({"plans": [], "Message": "No hay planes registrados en el sistema"}), 200

    plans_list = [plan.to_dict(include_previous=True) for plan in plans]

    return jsonify({"plans": plans_list}), 200


def get_plan(name, academic_year):
    return ImprovementPlan.query.filter_by(name=name, academic_year=academic_year).first()


def get_plan_by_id(id):
    return ImprovementPlan.query.filter_by(id=id).first()


def get_plan_response(id_):
    decoded, message, status = validate_token()
    if message:
        return message, status

    plan = ImprovementPlan.query.filter_by(id=id_).first()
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


def create_plan():
    data = request.get_json()
    if not data or 'name' not in data or 'user_id' not in data or 'create_date' not in data:
        return jsonify({'Error': 'Faltan campos requeridos'}), 400
    print(data)
    name = data['name']
    user = User.query.get(data["user_id"])
    if not user:
        return jsonify({"Error": "El usuario no existe"}), 404
    active_year = get_active_academic_year()
    if not active_year:
        return jsonify({"Error": "No hay curso académico activo"}), 400

    existing_plan = ImprovementPlan.query.filter_by(
        academic_year_id=active_year.id,
        user_id=data["user_id"]
    ).order_by(desc(ImprovementPlan.version)).first()
    if existing_plan:
        return jsonify({"Error": "Ya existe un plan de mejora para este usuario en el curso académico activo"}), 409

    degree_id = get_degree_user(data["user_id"])
    if not degree_id:
        return jsonify({"Error": "El usuario no tiene un grado asociado"}), 400

    try:
        plan = ImprovementPlan(
            name=name,
            academic_year_id=active_year.id,
            degree_id=degree_id,
            user_id=data["user_id"],
            status="Borrador",
            description=data.get("description"),
            create_date=date.fromisoformat(data["create_date"])
        )
        db.session.add(plan)
        db.session.flush()
        actions_data = data.get("actions", [])
        for action_data in actions_data:
            action = ImprovementAction(
                plan_id=plan.id,
                name=action_data["name"],
                origin=action_data["origin"],
                accua_recommendations=action_data.get("accua_recommendations"),
                criterios = action_data.get("criterios", []),
                description=action_data.get("description"),
                scope=action_data.get("scope"),
                objectives=action_data.get("objectives"),
                execution_responsible_id=plan.user_id,
                priority=action_data.get("priority"),
                start_date=date.fromisoformat(action_data["start_date"]) if action_data.get("start_date") else None,
                end_date=date.fromisoformat(action_data["end_date"]) if action_data.get("end_date") else None,

            )
            db.session.add(action)
            db.session.flush()
            indicators_data = action_data.get("indicators", [])
            for indicator_data in indicators_data:
                indicator = Indicators(
                    name=indicator_data["name"],
                    start_value=indicator_data.get("start_value"),
                    objective_value=indicator_data.get("objective_value"),
                    accion_id=action.id
                )
                db.session.add(indicator)
        db.session.commit()
        return jsonify({"message": "Plan registrado con exito"}), 201
    except Exception as e:
        db.session.rollback()
        print(str(e))
        return jsonify({"Error": "Error al registrar un plan", "Detalle": str(e)}), 500


def delete_plan(id_):
    decoded, message, status = validate_token(roles=[3])
    if message:
        return message, status

    active_year = get_active_academic_year()
    if not active_year:
        return jsonify({"Error": "No hay curso académico activo"}), 400

    plan = get_plan_by_id(id_)
    if not plan:
        return jsonify({"Error": "No existe un plan con ese identificador"}), 404

    if plan.academic_year != active_year.year:
        return jsonify({"Error": "Solo puedes modificar planes del curso académico activo"}), 403

    try:
        db.session.delete(plan)
        db.session.commit()
        return jsonify({"message": "Plan eliminado con exito"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"Error": "Error al eliminar un plan", "Detalle": str(e)}), 500


def approve_plan(id_):
    decoded, message, status = validate_token(roles=[3])
    if message:
        return message, status
    data = request.get_json()
    approval_date = data.get("approval_date")
    approval_url = data.get("approval_url")

    if not approval_date or not approval_url:
        return jsonify({"Error": "Se requiere fecha y URL de aprobación"}), 400

    plan = get_plan_by_id(id_)
    if not plan:
        return jsonify({"Error": "Plan no encontrado"}), 404

    if plan.status == "Aprobado":
        return jsonify({"Error": "Este plan ya está aprobado"}), 400

    try:
        plan.status = "Aprobado"
        plan.approval_date = date.fromisoformat(approval_date)
        plan.approval_url = approval_url
        db.session.commit()
        return jsonify({"message": "Plan aprobado correctamente"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"Error": "No se pudo aprobar el plan", "Detalle": str(e)}), 500





def safe_text(value):
    """Convierte None en guion, listas/dicts en texto plano"""
    if not value:
        return "—"
    if isinstance(value, (list, dict)):
        return ", ".join(map(str, value))
    return str(value)


def generate_plan_pdf(plan_id):
    plan = get_plan_by_id(plan_id)
    if not plan:
        return jsonify({"Error": "No existe el plan"}), 404

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=40,
        rightMargin=40,
        topMargin=40,
        bottomMargin=40,
    )
    elements = []

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="NormalSmall", parent=styles["Normal"], fontSize=9, leading=11))

    for idx, action in enumerate(plan.actions, start=1):
        # 🔹 Cabecera
        cabecera = Table([
            [
                Paragraph("Sistema de Garantía de Calidad de<br/>de la Universidad de Córdoba.", styles["NormalSmall"]),
                Paragraph("Imagen corporativa<br/>Centro", styles["NormalSmall"])
            ]
        ], colWidths=[350, 150])
        cabecera.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))
        elements.append(cabecera)
        elements.append(Spacer(1, 10))

        # 🔹 Título
        titulo = Table([
            [Paragraph("<b>PLAN DE MEJORA DEL CENTRO</b><br/>Curso Académico XX/XX", styles["NormalSmall"])]
        ], colWidths=[500])
        titulo.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ]))
        elements.append(titulo)
        elements.append(Spacer(1, 12))

        # 🔹 Bloque de campos básicos
        datos_accion = [
            ["Origen", f"[{'X' if action.origin == 'Recomendación ACCUA' else ' '}] ACCUA   "
                       f"[{'X' if action.origin == 'Propuesta CGCC' else ' '}] CGCC"],
            ["Recomendaciones ACCUA", safe_text(action.accua_recommendations)],
            ["Descripción", safe_text(action.description)],
            ["Objetivos", safe_text(action.objectives)],
            ["Alcance", safe_text(action.scope)],
            ["Prioridad", f"[{'X' if action.priority == 'Alta' else ' '}] Alta   "
                          f"[{'X' if action.priority == 'Media' else ' '}] Media   "
                          f"[{'X' if action.priority == 'Baja' else ' '}] Baja"],
            ["Responsable", safe_text(action.execution_responsible_id)],
            ["Fechas", f"{action.start_date or ''} → {action.end_date or ''}"],
        ]
        tabla = Table(datos_accion, colWidths=[150, 350])
        tabla.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))
        elements.append(tabla)
        elements.append(Spacer(1, 12))

        # 🔹 Criterios
        criterios_row = [
            Paragraph("Criterios de la Guía IMPLANTA en el que se incardina la acción "
                      "(señalar con el color rojo)<br/><i>"
                      "1. Pertinencia política 2. Pertinencia académica 3. Personal académico "
                      "4. Gestión de los recursos materiales y servicios 5. Resultados de aprendizaje y rendimiento académico</i>",
                      styles["NormalSmall"]),
            "1", "2", "3", "4", "5"
        ]
        criterios_valores = [
            "",
            "X" if str(action.criterios) == "1" else "",
            "X" if str(action.criterios) == "2" else "",
            "X" if str(action.criterios) == "3" else "",
            "X" if str(action.criterios) == "4" else "",
            "X" if str(action.criterios) == "5" else "",
        ]
        criterios_tabla = Table([criterios_row, criterios_valores], colWidths=[250, 50, 50, 50, 50, 50])
        criterios_tabla.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
            ("ALIGN", (1, 0), (-1, -1), "CENTER"),
        ]))
        elements.append(criterios_tabla)
        elements.append(Spacer(1, 12))

        # 🔹 Indicadores
        if action.indicators:
            ind_data = [["Indicador", "Inicial", "Objetivo"]]
            for ind in action.indicators:
                ind_data.append([
                    safe_text(ind.name),
                    safe_text(ind.start_value),
                    safe_text(ind.objective_value),
                ])
            tabla_ind = Table(ind_data, colWidths=[250, 100, 100])
            tabla_ind.setStyle(TableStyle([
                ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
                ("ALIGN", (1, 1), (-1, -1), "CENTER"),
            ]))
            elements.append(tabla_ind)
            elements.append(Spacer(1, 12))

        # 🔹 Financiación
        datos_fin = [
            ["Financiación CAPM", f"[{'X' if getattr(action, 'requires_funding', False) else ' '}] Sí   "
                                  f"[{'X' if not getattr(action, 'requires_funding', False) else ' '}] No"],
            ["Detalle", safe_text(getattr(action, 'expense_detail', ''))],
        ]
        tabla_fin = Table(datos_fin, colWidths=[150, 350])
        tabla_fin.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ]))
        elements.append(tabla_fin)

        # Cada acción en página aparte
        elements.append(PageBreak())

    # Exportar
    doc.build(elements)
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name=f"plan_{plan.id}.pdf", mimetype="application/pdf")


def get_plans_user():
    decoded, message, status = validate_token(roles=[2, 3])
    if message:
        return message, status

    plans = ImprovementPlan.query.filter_by(user_id=decoded.get('user_id')).all()

    if not plans:
        return jsonify({"plans": [], "Message": "No hay planes registrados en el sistema"}), 200

    plans_list = [plan.to_dict(include_previous=True) for plan in plans]

    return jsonify({"plans": plans_list}), 200

def plans_user(user_id):
    plans = ImprovementPlan.query.filter_by(user_id=user_id).all()
    if not plans:
        return False
    else:
        return True


def get_plan_with_actions(plan_id):
    decoded, message, status = validate_token()
    if message:
        return message, status

    plan = ImprovementPlan.query.filter_by(id=plan_id).first()
    if not plan:
        return jsonify({"Error": "No existe un plan con ese identificador"}), 404

    plan_data = plan.to_dict(include_previous=True)
    return jsonify({"plan": plan_data}), 200


def update_plan(plan_id):
    decoded, message, status = validate_token(roles=[3])
    if message:
        return message, status

    active_year = get_active_academic_year()
    if not active_year:
        return jsonify({"Error": "No hay curso académico activo"}), 400

    plan = get_plan_by_id(plan_id)
    if not plan:
        return jsonify({"Error": "No existe un plan con ese identificador"}), 404

    if plan.academic_year.year != active_year.year:
        return jsonify({"Error": "Solo puedes modificar planes del curso académico activo"}), 403

    data = request.get_json()
    name = data['name']
    description = data['description']
    actions_data = data.get("actions", [])

    try:
        if plan.status.lower() == "borrador":
            plan.name = name
            plan.description = description
            plan.create_date = date.today()

            existing_actions = {a.id: a for a in ImprovementAction.query.filter_by(plan_id=plan.id).all()}
            received_action_ids = []

            for action_data in actions_data:
                action_id = action_data.get("id")

                if action_id and action_id in existing_actions:
                    action = existing_actions[action_id]
                    received_action_ids.append(action_id)

                    action.name = action_data["name"]
                    action.origin = action_data["origin"]
                    action.accua_recommendations = action_data.get("accua_recommendations")
                    action.criterios = json.dumps(action_data.get("criterios", []))
                    action.description = action_data.get("description")
                    action.scope = action_data.get("scope")
                    action.objectives = action_data.get("objectives")
                    action.priority = action_data.get("priority")
                    action.start_date = date.fromisoformat(action_data["start_date"]) if action_data.get("start_date") else None
                    action.end_date = date.fromisoformat(action_data["end_date"]) if action_data.get("end_date") else None

                    existing_indicators = {i.id: i for i in action.indicators}
                    received_ind_ids = []

                    for indicator_data in action_data.get("indicators", []):
                        ind_id = indicator_data.get("id")

                        if ind_id and ind_id in existing_indicators:
                            indicator = existing_indicators[ind_id]
                            received_ind_ids.append(ind_id)
                            indicator.name = indicator_data["name"]
                            indicator.start_value = indicator_data.get("start_value")
                            indicator.objective_value = indicator_data.get("objective_value")
                        else:
                            indicator = Indicators(
                                name=indicator_data["name"],
                                start_value=indicator_data.get("start_value"),
                                objective_value=indicator_data.get("objective_value"),
                                accion_id=action.id
                            )
                            db.session.add(indicator)

                    for ind_id, indicator in existing_indicators.items():
                        if ind_id not in received_ind_ids:
                            db.session.delete(indicator)

                else:
                    new_action = ImprovementAction(
                        plan_id=plan.id,
                        name=action_data["name"],
                        origin=action_data["origin"],
                        accua_recommendations=action_data.get("accua_recommendations"),
                        criterios = action_data.get("criterios", []),
                        description=action_data.get("description"),
                        scope=action_data.get("scope"),
                        objectives=action_data.get("objectives"),
                        execution_responsible_id=plan.user_id,
                        priority=action_data.get("priority"),
                        start_date=date.fromisoformat(action_data["start_date"]) if action_data.get("start_date") else None,
                        end_date=date.fromisoformat(action_data["end_date"]) if action_data.get("end_date") else None,
                    )
                    db.session.add(new_action)
                    db.session.flush()
                    received_action_ids.append(new_action.id)

                    for indicator_data in action_data.get("indicators", []):
                        indicator = Indicators(
                            name=indicator_data["name"],
                            start_value=indicator_data.get("start_value"),
                            objective_value=indicator_data.get("objective_value"),
                            accion_id=new_action.id
                        )
                        db.session.add(indicator)

            for action_id, action in existing_actions.items():
                if action_id not in received_action_ids:
                    db.session.delete(action)

            db.session.commit()
            return jsonify({"message": "Plan en borrador actualizado con éxito"}), 200

        elif plan.status.lower() == "aprobado":
            latest_version = db.session.query(db.func.max(ImprovementPlan.version)) \
                .filter_by(old_plan=plan.old_plan or plan.id) \
                .scalar()
            new_version = (latest_version or plan.version) + 1
            approval_date_str = date.today().strftime("%Y%m%d")
            user = User.query.get(decoded['user_id'])
            new_name = f"{user.username}_{approval_date_str}"

            new_plan = ImprovementPlan(
                name=new_name,
                academic_year_id=active_year.id,
                degree_id=plan.degree_id,
                user_id=plan.user_id,
                status="Borrador",
                description=description,
                create_date=date.today(),
                version=new_version,
                old_plan=plan.id
            )
            db.session.add(new_plan)
            db.session.flush()

            for action_data in actions_data:
                action = ImprovementAction(
                    plan_id=new_plan.id,
                    name=action_data["name"],
                    origin=action_data["origin"],
                    accua_recommendations=action_data.get("accua_recommendations"),
                    criterios=json.dumps(action_data.get("criterios", [])),
                    description=action_data.get("description"),
                    scope=action_data.get("scope"),
                    objectives=action_data.get("objectives"),
                    execution_responsible_id=new_plan.user_id,
                    priority=action_data.get("priority"),
                    start_date=date.fromisoformat(action_data["start_date"]) if action_data.get("start_date") else None,
                    end_date=date.fromisoformat(action_data["end_date"]) if action_data.get("end_date") else None,
                )
                db.session.add(action)
                db.session.flush()

                for indicator_data in action_data.get("indicators", []):
                    indicator = Indicators(
                        name=indicator_data["name"],
                        start_value=indicator_data.get("start_value"),
                        objective_value=indicator_data.get("objective_value"),
                        accion_id=action.id
                    )
                    db.session.add(indicator)

            db.session.commit()
            return jsonify({"message": f"Nueva versión creada con éxito (v{new_version})"}), 201

        else:
            return jsonify({"Error": "El estado del plan no permite modificaciones"}), 400

    except Exception as e:
        db.session.rollback()
        print(str(e))
        return jsonify({"Error": "Error al modificar un plan", "Detalle": str(e)}), 500


