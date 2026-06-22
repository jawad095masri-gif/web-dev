from app.extensions import db


class free_lanceprofile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), unique=True, nullable=False)
    name = db.Column(db.String(255))
    skill = db.Column(db.String(255))
    portfolio_link = db.Column(db.String(255))
    profile_image = db.Column(db.String(255), default='uploads/profile_pics/default_profile.png')
     


