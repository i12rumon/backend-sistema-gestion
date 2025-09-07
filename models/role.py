# models/degree.py
from models import db

class Role(db.Model):
    __tablename__ = 'Role'
    role_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(110), unique=True, nullable=False)