from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Review(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text, nullable=True)

    reviewer_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    reviewee_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

 
    reviewer = db.relationship(
        "User",
        foreign_keys=[reviewer_id],
        backref="given_reviews"
    )

    reviewee = db.relationship(
        "User",
        foreign_keys=[reviewee_id],
        backref="received_reviews"
    )

    def __repr__(self):
        return f"<Review {self.rating}⭐ by User {self.reviewer_id} → User {self.reviewee_id}>"