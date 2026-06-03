import enum
from flask_sqlalchemy import SQLAlchemy
from app.association import user_services

db = SQLAlchemy()
class UserRole(enum.Enum):
    ADMIN = "admin"
    COMPANY = "company"
    FREELANCER = "freelancer"

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)

    password = db.Column(db.String(120), nullable=False)
    services = db.relationship(
    "Service",
    secondary=user_services,
    backref="users"
)


    role = db.Column(
        db.Enum(UserRole),
        nullable=False,
        default=UserRole.FREELANCER
    )

    created_at = db.Column(
        db.DateTime,
        default=db.func.current_timestamp()
    )

    def __repr__(self):
        return f"<User {self.username} - {self.role.value}>"