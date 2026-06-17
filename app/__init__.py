import os
from flask import Flask
from app.extensions import db

def create_app():

    app = Flask(__name__, template_folder="../templates", static_folder="../static")

    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SECRET_KEY"] = "secret"

    app.config["UPLOAD_FOLDER"] = os.path.join(app.static_folder, "uploads", "verification_docs")
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    db.init_app(app)

    from app.routes.route import main_bp
    from app.routes.auth import auth_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    from app.routes.admin import admin_bp

    app.register_blueprint(admin_bp)

    from app.review import Review
    with app.app_context():
        Review.__table__.create(bind=db.engine, checkfirst=True)

    return app