from flask import Blueprint
from controllers.improvement_plans_controller import get_plans, create_plan, approve_plan, generate_plan_pdf, \
    get_plans_user, get_plan_with_actions, update_plan

plan_bp = Blueprint('improvement_plans', __name__)

plan_bp.route('/plans', methods=['GET'])(get_plans)
plan_bp.route('/plans/new', methods=['POST'])(create_plan)
plan_bp.route('/plans/<int:id_>/approve', methods=['PUT'])(approve_plan)
plan_bp.route('/plans/<int:plan_id>', methods=['GET'])(get_plan_with_actions)
plan_bp.route('/plans/<int:plan_id>/pdf', methods=['GET'])(generate_plan_pdf)
plan_bp.route('/plans-user', methods=['GET'])(get_plans_user)
plan_bp.route('/plans/<int:plan_id>', methods=['PUT'])(update_plan)
