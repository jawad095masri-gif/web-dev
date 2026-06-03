from flask_sqlalchemy import SQLAlchemy
db = SQLAlchemy()
class free_lanceprofile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), unique=True, nullable=False)
    skills = db.Column(db.Text)
    portfolio_link = db.Column(db.String(255))


