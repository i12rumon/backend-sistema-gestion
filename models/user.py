from werkzeug.security import generate_password_hash, check_password_hash
from .role import Role
from .degree import Degree
from models import db


class User(db.Model):
    __tablename__ = 'user'
    user_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(70), unique=False, nullable=False)
    username = db.Column(db.String(200), unique=False, nullable=False)
    email = db.Column(db.String(110), unique=True, nullable=False)
    password = db.Column(db.String(128), nullable=False)
    role_id = db.Column(db.Integer, db.ForeignKey(Role.role_id))
    role = db.relationship(Role, backref='users')
    degree_id = db.Column(db.Integer, db.ForeignKey(Degree.degree_id))
    degree = db.relationship(Degree, backref='users')

    def set_password(self, password):
        self.password = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password, password)

    def to_dict(self):
        return {
            "user_id": self.user_id,
            "name": self.name,
            "username": self.username,
            "email": self.email,
            "degree": self.degree_id,
            "password": self.password,
            "role_id": self.role_id
        }
