# models/indicators.py
from models import db


class Indicators(db.Model):
    __tablename__ = 'Indicators'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    start_value = db.Column(db.String(50))
    objective_value = db.Column(db.String(50))
    accion_id = db.Column(db.Integer, db.ForeignKey('Improvement_action.id'))
