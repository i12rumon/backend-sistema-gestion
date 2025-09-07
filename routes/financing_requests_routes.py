from flask import Blueprint

from controllers.financing_requests_controller import create_financing_request, get_financing_requests, \
    status_financing_requests, upload_financing_pdf, download_financing_pdf, get_financing_request_user

financing_bp = Blueprint('financing_requests', __name__)
financing_bp.route('/financing-requests/<int:plan_id>', methods=['POST'])(create_financing_request)
financing_bp.route('/financing-requests', methods=['GET'])(get_financing_requests)
financing_bp.route('/financing-requests/responsable', methods=['GET'])(get_financing_request_user)
@financing_bp.route('/financing-requests/<int:financing_id>/approve', methods=['PUT'])
def approve_financing_request(financing_id):
    return status_financing_requests(financing_id, 'approve')
@financing_bp.route('/financing-requests/<int:financing_id>/decline', methods=['PUT'])
def decline_financing_request(financing_id):
    return status_financing_requests(financing_id, 'decline')
financing_bp.route('/financing-requests/<int:financing_id>/upload-pdf', methods=['POST'])(upload_financing_pdf)
financing_bp.route('/financing-requests/<int:financing_id>/download-pdf', methods=['GET'])(download_financing_pdf)
