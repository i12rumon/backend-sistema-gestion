# models/call_for_proposals.py
from models import db


class CallForProposals(db.Model):
    __tablename__ = 'calls_for_proposals'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(50), nullable=False, default="Abierta")

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "start_date": self.start_date.strftime('%#d de %B de %Y'),
            "end_date": self.end_date.strftime('%#d de %B de %Y'),
            "status": self.status
        }

