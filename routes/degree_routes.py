from flask import Blueprint
from controllers.degree_controller import get_degrees, create_degree, delete_degree, modify_degree,get_degree_response

degree_bp = Blueprint('degree', __name__)

degree_bp.route('/degrees', methods=['GET'])(get_degrees)
degree_bp.route('/new-degree', methods=['POST'])(create_degree)
degree_bp.route('/degree/<int:id_>', methods=['DELETE'])(delete_degree)
degree_bp.route('/degree/<int:id_>', methods=['GET'])(get_degree_response)
degree_bp.route('/degree/<int:degree_id>', methods=['PUT'])(modify_degree)

