from flask import Blueprint
from controllers.users_controller import get_users,get_user, get_name, delete_user, get_user_response, modify_user

user_bp = Blueprint('users', __name__)

user_bp.route('/users', methods=['GET'])(get_users)
user_bp.route('/users/name', methods=['GET'])(get_name)
user_bp.route('/user/<int:id_>', methods=['DELETE'])(delete_user)
user_bp.route('/user/<int:id_>', methods=['GET'])(get_user_response)
user_bp.route('/user/<int:user_id>', methods=['PUT'])(modify_user)
user_bp.route('/user', methods=['GET'])(get_user)


