from datetime import datetime
from app.extensions import db


class SavedTender(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    tender_id = db.Column(db.Integer, db.ForeignKey('tender.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
