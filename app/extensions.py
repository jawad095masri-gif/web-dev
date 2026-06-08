"""
Extensions - Centralized initialization of Flask extensions
All extensions are initialized here without an app context
"""

from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()


 
company_services = db.Table(
    'company_services',
    db.Column('company_id', db.Integer, db.ForeignKey('company.id')),
    db.Column('service_id', db.Integer, db.ForeignKey('service.id'))
)

tender_services = db.Table(
    'tender_services',
    db.Column('tender_id', db.Integer, db.ForeignKey('tender.id')),
    db.Column('service_id', db.Integer, db.ForeignKey('service.id'))
)
