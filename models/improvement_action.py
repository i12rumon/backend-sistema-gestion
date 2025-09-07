# models/improvement_action.py
from models import db
from models.improvement_plans import ImprovementPlan


class ImprovementAction(db.Model):
    __tablename__ = 'Improvement_action'
    id = db.Column(db.Integer, primary_key=True)
    plan_id = db.Column(db.Integer, db.ForeignKey(ImprovementPlan.id))
    name = db.Column(db.String(100), nullable=False)
    origin = db.Column(db.Enum('Recomendación ACCUA', 'Propuesta CGCC'), nullable=False)
    accua_recommendations = db.Column(db.Text, nullable=True)
    execution_responsible_id =db.Column(db.Integer, nullable=False)
    criterios = db.Column(db.JSON, nullable=True)
    description = db.Column(db.Text, nullable=True)
    scope = db.Column(db.Text, nullable=True)
    objectives = db.Column(db.Text, nullable=True)
    priority = db.Column(db.Enum('Alta', 'Media', 'Baja'),nullable=True)
    start_date = db.Column(db.Date, nullable=True)
    end_date = db.Column(db.Date, nullable=True)

    indicators = db.relationship(
        "Indicators",
        backref="action",
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "plan_id": self.plan_id,
            "name": self.name,
            "origin": self.origin,
            "accua_recommendations": self.accua_recommendations,
            "criterios": self.criterios.split(',') if self.criterios else [],
            "description": self.description,
            "objectives": self.objectives,
            "scope": self.scope,
            "priority": self.priority,
            "execution_responsible_id": self.execution_responsible_id,
            "start_date": self.start_date,
            "end_date": self.end_date,
        }
