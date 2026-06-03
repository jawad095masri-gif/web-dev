from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Companyprofile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), unique=True, nullable=False)
    company_name = db.Column(db.String(120), nullable=False)
    services = db.Column(db.Text)
    verified = db.Column(db.Boolean, default=False)