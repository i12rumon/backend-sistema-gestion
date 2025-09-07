from flask import Blueprint
from controllers.call_for_proposals_controller import edit_call_for_proposals, close_call_for_proposals, \
    set_active_call_for_proporsal, get_calls

calls_bp = Blueprint('calls', __name__)
calls_bp.route('/calls', methods=['POST'])(set_active_call_for_proporsal)
calls_bp.route('/calls', methods=['GET'])(get_calls)
calls_bp.route('/calls/<int:call_id>/edit', methods=['PUT'])(edit_call_for_proposals)
calls_bp.route('/calls/<int:call_id>/close', methods=['PUT'])(close_call_for_proposals)
