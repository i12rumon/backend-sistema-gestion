from flask import Flask
from config.config import Config
from models.user import db
from routes.auth_routes import auth_bp
from routes.financing_requests_routes import financing_bp
from routes.user_routes import user_bp
from routes.degree_routes import degree_bp
from routes.plan_routes import plan_bp
from routes.academic_year_routes import year_bp
from routes.call_for_proposals_routes import calls_bp
from flask_cors import CORS

app = Flask(__name__)  # Press Ctrl+F8 to toggle the breakpoint.
app.config.from_object(Config)
CORS(app)
db.init_app(app)
app.register_blueprint(auth_bp)
app.register_blueprint(user_bp)
app.register_blueprint(degree_bp)
app.register_blueprint(plan_bp)
app.register_blueprint(year_bp)
app.register_blueprint(calls_bp)
app.register_blueprint(financing_bp)
with app.app_context():
    db.create_all()
if __name__ == '__main__':
    app.run(debug=True)


