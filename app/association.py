#this page is for association table  many to many relation ships only .
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

user_services = db.Table(
    "user_services",
    db.Column("user_id", db.Integer, db.ForeignKey("user.id"), primary_key=True),
    db.Column("service_id", db.Integer, db.ForeignKey("service.id"), primary_key=True)
)
tender_services = db.Table(
    "tender_services",
    db.Column("tender_id", db.Integer, db.ForeignKey("tender.id"), primary_key=True),
    db.Column("service_id", db.Integer, db.ForeignKey("service.id"), primary_key=True)
)