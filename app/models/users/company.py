from app.extensions import db


class Companyprofile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), unique=True, nullable=False)
    company_name = db.Column(db.String(120), nullable=False)
    services = db.Column(db.Integer, nullable=True) 
    verified = db.Column(db.Boolean, default=False)
    phone = db.Column(db.String(20))
    linked_in = db.Column(db.String(255))
    website = db.Column(db.String(255))
    github = db.Column(db.String(255))
    profile_image = db.Column(db.String(255), default='uploads/profile_pics/default_profile.png')
    rating = db.Column(db.Float, default=0.0)