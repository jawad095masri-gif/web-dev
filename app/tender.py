from datetime import datetime

from app.extensions import db, tender_services


class Tender(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companyprofile.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    status = db.Column(db.String(50), nullable=False, default='open')
    start_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    end_date = db.Column(db.DateTime, nullable=True)
    budget = db.Column(db.Float, nullable=True)
    deadline = db.Column(db.DateTime, nullable=True)
    services = db.relationship(
    "Service",
    secondary=tender_services,
    backref="tenders"
)
    company = db.relationship("Companyprofile", backref="tenders_posted")
    applications = db.relationship("TenderApplication", backref="tender", lazy=True)
