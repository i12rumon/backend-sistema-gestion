# models/financing_requests.py
from sqlalchemy import LargeBinary

from models import db
from models.call_for_proposals import CallForProposals
from models.improvement_action import ImprovementAction
from models.improvement_plans import ImprovementPlan
from models.user import User


class FinancingRequest(db.Model):
    __tablename__ = 'financing_requests'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey(User.user_id))
    plan_id = db.Column(db.Integer, db.ForeignKey(ImprovementPlan.id))
    action_id = db.Column(db.Integer, db.ForeignKey(ImprovementAction.id))
    call_for_proposal_id = db.Column(db.Integer, db.ForeignKey(CallForProposals.id))
    details_financing = db.Column(db.String(200), nullable=True)
    estimated_date = db.Column(db.Date, nullable=False)
    solicited_amount = db.Column(db.Numeric(precision=12, scale=2), nullable=True)
    status = db.Column(db.String(50), nullable=False, default="Pendiente")
    payment_receipt = db.Column(LargeBinary)
    payment_receipt_filename = db.Column(db.String(255))
    payment_receipt_type = db.Column(db.String(100))

    #Relaciones
    user = db.relationship('User', backref='financing_requests')
    improvement_plan = db.relationship('ImprovementPlan', backref='financing_requests')
    call_for_proposal = db.relationship('CallForProposals', backref='financing_requests')
    action = db.relationship('ImprovementAction', backref='financing_requests')
    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "user": self.user.name,
            "plan_id": self.plan_id,
            "action_id": self.action_id,
            "action": self.action.name,
            "call_for_proposal_id": self.call_for_proposal_id,
            "call_for_proposals":  self.call_for_proposal.title,
            "details_financing": self.details_financing,
            "estimated_date": self.estimated_date.strftime('%Y-%m-%d'),
            "solicited_amount": float(self.solicited_amount) if self.solicited_amount else None,
            "status": self.status,
            "plan_title": self.improvement_plan.name if self.improvement_plan else None,
            "call_title": self.call_for_proposal.title if self.call_for_proposal else None
        }
