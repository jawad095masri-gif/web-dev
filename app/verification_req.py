from datetime import datetime
from app.extensions import db

class VerificationRequest(db.Model):
    __tablename__ = 'VerificationRequest'

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("companyprofile.id"), unique=True, nullable=False)
    document_photo = db.Column(db.String(255), nullable=False)
    message = db.Column(db.Text)
    status = db.Column(db.String(20), default="pending")