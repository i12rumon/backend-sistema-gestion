
from models import db


class AcademicYear(db.Model):
    __tablename__ = 'academic_years'
    id = db.Column(db.Integer, primary_key=True)
    year = db.Column(db.String(9), unique=True, nullable=False)
    is_active = db.Column(db.Boolean, default=False)

    def __repr__(self):
        return f"<AcademicYear {self.year} (activo={self.is_active})>"

    def to_dict(self):
        return {
            "id": self.id,
            "year": self.year,
            "is_active": self.is_active
        }