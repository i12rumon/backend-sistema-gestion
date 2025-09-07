from models import db


class Degree(db.Model):
    __tablename__ = 'Degree'
    degree_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200))
    type = db.Column(db.String(200))

    def to_dict(self):
        return {
            "degree_id": self.degree_id,
            "name": self.name,
            "type": self.type
        }
