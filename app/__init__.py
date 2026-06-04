from flask import Flask
from app.extensions import db

def create_app():

    app = Flask(
        __name__,
        template_folder="../templates",
        static_folder="../static"
    )

    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SECRET_KEY"] = "secret"

    db.init_app(app)

    # IMPORT MODELS (so db.create_all() knows about them)
    from app.models.users.user import User
    from app.models.users.company import Companyprofile
    from app.models.users.freelance import free_lanceprofile
    from app.models.service import Service
    from app.tender import Tender
    from app.tenderapplication import TenderApplication
    from app.meeting import Meeting
    from app.review import Review

    # IMPORT BLUEPRINTS (DO NOT CREATE THEM HERE)
    from app.routes.route import main_bp, auth_bp

    # REGISTER BLUEPRINTS
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)

    return app