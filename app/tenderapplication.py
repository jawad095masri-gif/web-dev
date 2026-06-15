from datetime import datetime
from app.extensions import db


class TenderApplication(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

    tender_id = db.Column(db.Integer, db.ForeignKey('tender.id'), nullable=False)

    message = db.Column(db.Text, nullable=True)
    proposed_price = db.Column(db.Float, nullable=True)
    document_path = db.Column(db.String(255), nullable=True)

    status = db.Column(
        db.String(20),
        default="pending"
    )

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Application User {self.user_id} → Tender {self.tender_id}>"