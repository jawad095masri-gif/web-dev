import os
from flask import Blueprint, current_app, redirect, render_template, request, session, url_for
from werkzeug.utils import secure_filename
from app.extensions import db
from app.models.service import Service
from app.models.users.user import User, UserRole
from app.models.users.company import Companyprofile
from app.models.users.freelance import free_lanceprofile
main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def home():
    return render_template("Home.html")


@main_bp.route("/contact")
def contact():
    return render_template("contact.html")


@main_bp.route("/test")
def test():
    return render_template("test.html")
@main_bp.route("/roles", methods=["GET", "POST"])
def roles():

    if request.method == "POST":

        user_id = session.get("user_id")

        if not user_id:
            return "Not logged in", 401

        user = User.query.get(user_id)

        if not user:
            return "User not found", 404

        role = request.form.get("role")

        if not role:
            return "Role is required", 400

        # =========================
        # COMPANY FLOW
        # =========================
        if role == "company":

            user.role = UserRole.COMPANY

            company = Companyprofile(
                company_name="",
                user_id=user.id
            )

            db.session.add(company)
            db.session.commit()

            session["company_id"] = company.id

            return redirect(url_for("main.company_setup"))

        # =========================
        # FREELANCER FLOW
        # =========================
        elif role == "freelancer":

            user.role = UserRole.FREELANCER

            freelancer = free_lanceprofile(
                skill="",
                
                user_id=user.id
            )

            db.session.add(freelancer)
            db.session.commit()

            session["freelancer_id"] = freelancer.id

            return redirect(url_for("main.freelancer_setup"))

        else:
            return "Invalid role", 400

    return render_template("chooserole.html")
@main_bp.route("/company_setup", methods=["GET", "POST"])
def company_setup():

    company_id = session.get("company_id")
<<<<<<< HEAD
    if not  company_id:
=======

    if not company_id:
>>>>>>> 18890a274afbffa2a7286efe709781e055a07ca2
        return "Company not found in session", 400

    company = Companyprofile.query.get(company_id)

    services = Service.query.all()

    if request.method == "POST":

        company_name = request.form.get("company_name")
        selected_services = request.form.getlist("services")
        selected_objs = Service.query.filter(Service.id.in_(selected_services)).all()

        company.company_name = company_name
        company.services = ",".join(s.name for s in selected_objs)

        document = request.files.get("document")

        if document and document.filename:
            filename = secure_filename(f"company_{company.id}_{document.filename}")
            document.save(os.path.join(current_app.config["UPLOAD_FOLDER"], filename))
            company.document = filename

        db.session.commit()

        return redirect(url_for("main.feed"))

    return render_template(
        "company_creation.html",
        company=company,
        services=services
    )
@main_bp.route("/freelancer_setup", methods=["GET", "POST"])
def freelancer_setup():

    freelancer_id = session.get("freelancer_id")

    if not freelancer_id:
        return "Freelancer not found in session", 400

    freelancer = free_lanceprofile.query.get(freelancer_id)

    services = Service.query.all()

    if request.method == "POST":

        lancer_name = request.form.get("Lancer_name")

      
        selected_services = request.form.getlist("services")

        freelancer.name = lancer_name 
   
        freelancer.services = ",".join(selected_services)

        db.session.commit()

        return redirect(url_for("main.feed"))

    return render_template(
        "freelance_creation.html",
         company=freelancer,
        services=services
    )
@main_bp.route("/feed", methods=["GET","POST"])
def feed():
    user_id = session.get("user_id")
    ser = User.query.get(user_id) if user_id else None
    return render_template("feed.html")
@main_bp.route("/feed/profile", methods=["GET", "POST"])
def profile():
    user_id = session.get("user_id")
    user = User.query.get(user_id) if user_id else None
    user_company = Companyprofile.query.filter_by(user_id=user_id).first() if user_id else None

    if request.method == "POST" and user_company:
        action = request.form.get("action")

        if action == "Save":
            user_company.phone = request.form.get("phone")
            user_company.linked_in = request.form.get("linkedin")
            user_company.website = request.form.get("website")
            user_company.github = request.form.get("github")

            import json
            services = request.form.get("services")

            if services:
                user_company.services = ",".join(json.loads(services))

            document = request.files.get("document")

            if document and document.filename:
                filename = secure_filename(f"company_{user_company.id}_{document.filename}")
                document.save(os.path.join(current_app.config["UPLOAD_FOLDER"], filename))
                user_company.document = filename

            db.session.commit()

    services = []

    if user_company and user_company.services:
        services = [s.strip() for s in user_company.services.split(",") if s.strip()]

    return render_template(
        "profile.html",
        user=user,
        company=user_company,
        services=services
    )
