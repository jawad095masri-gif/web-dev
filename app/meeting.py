from app.extensions import db

class Meeting(db.Model):
     

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    title = db.Column(db.String, nullable=False)
    description = db.Column(db.Text, nullable=False)
    scheduled_time = db.Column(db.DateTime, nullable=False)
    sender_id = db.Column(db.Integer, db.ForeignKey('companyprofile.id'), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey('companyprofile.id'), nullable=False)
    status = db.Column(db.String, default='pending', nullable=False)

    sender = db.relationship('Companyprofile', foreign_keys=[sender_id])
    receiver = db.relationship('Companyprofile', foreign_keys=[receiver_id])