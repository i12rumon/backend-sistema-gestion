# models/improvement_plans.py
from models import db
from models.degree import Degree
from models.user import User
from models.academic_year import AcademicYear


class ImprovementPlan(db.Model):
    __tablename__ = 'improvement_plans'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    academic_year_id = db.Column(db.Integer, db.ForeignKey(AcademicYear.id))
    degree_id = db.Column(db.Integer, db.ForeignKey(Degree.degree_id))
    user_id = db.Column(db.Integer, db.ForeignKey(User.user_id))
    status = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(200), nullable=True)
    create_date = db.Column(db.Date, nullable=False)
    approval_date = db.Column(db.Date, nullable=True)
    approval_url = db.Column(db.String(255), nullable=True)
    version = db.Column(db.Integer, default=1)
    old_plan = db.Column(db.Integer, db.ForeignKey('improvement_plans.id'), nullable=True)

    previous_plan = db.relationship(
        'ImprovementPlan',
        remote_side=[id],
        backref='next_versions',
        uselist=False
    )

    academic_year = db.relationship('AcademicYear', backref='plans')
    actions = db.relationship(
        "ImprovementAction",
        backref="plan",
        cascade="all, delete-orphan"
    )

    def to_dict(self, include_previous=False):
        actions_list = []
        for action in self.actions:
            indicators_list = []
            for ind in getattr(action, "indicators", []):
                indicators_list.append({
                    "id": ind.id,
                    "name": ind.name,
                    "start_value": ind.start_value,
                    "objective_value": ind.objective_value
                })
            actions_list.append({
                "id": action.id,
                "name": action.name,
                "origin": getattr(action, "origin", None),
                "accua_recommendations": getattr(action, "accua_recommendations", None),
                "criterios": getattr(action, "criterios", None),
                "description": getattr(action, "description", None),
                "objectives": getattr(action, "objectives", None),
                "scope": getattr(action, "scope", None),
                "priority": getattr(action, "priority", None),
                "start_date": action.start_date.strftime("%Y-%m-%d") if action.start_date else None,
                "end_date": action.end_date.strftime("%Y-%m-%d") if action.end_date else None,
                "indicators": indicators_list
            })

        data = {
            "id": self.id,
            "name": self.name,
            "academic_year": self.academic_year.year if self.academic_year else None,
            "degree_id": self.degree_id,
            "user_id": self.user_id,
            "status": self.status,
            "description": self.description,
            "create_date": self.create_date.strftime("%Y-%m-%d") if self.create_date else None,
            "approval_date": self.approval_date.strftime("%Y-%m-%d") if self.approval_date else None,
            "version": self.version,
            "old_plan": self.old_plan,
            "actions": actions_list
        }

        if include_previous and self.previous_plan:
            data["previous_version"] = self.previous_plan.to_dict(include_previous=True)

        return data


