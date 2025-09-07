from flask import Blueprint
from controllers.academic_year_controller import get_academic_years, set_active_academic_year

year_bp = Blueprint('academic_years', __name__)

year_bp.route('/academic-years', methods=['GET'])(get_academic_years)
year_bp.route('/academic-years/new', methods=['POST'])(set_active_academic_year)

