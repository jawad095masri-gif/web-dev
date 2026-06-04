"""
Extensions - Centralized initialization of Flask extensions
All extensions are initialized here without an app context
"""

from flask_sqlalchemy import SQLAlchemy

# Single SQLAlchemy instance used throughout the app
db = SQLAlchemy()


# Many-to-Many association tables
user_services = db.Table(
    'user_services',
    db.Column('user_id', db.Integer, db.ForeignKey('user.id'), primary_key=True),
    db.Column('service_id', db.Integer, db.ForeignKey('service.id'), primary_key=True)
)

tender_services = db.Table(
    'tender_services',
    db.Column('tender_id', db.Integer, db.ForeignKey('tender.id'), primary_key=True),
    db.Column('service_id', db.Integer, db.ForeignKey('service.id'), primary_key=True)
)
