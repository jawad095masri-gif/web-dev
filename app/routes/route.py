from flask import Blueprint, redirect, render_template, request, session, url_for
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

    if not company_id:
        return "Company not found in session", 400

    company = Companyprofile.query.get(company_id)

    services = Service.query.all()

    if request.method == "POST":

        company_name = request.form.get("company_name")
        selected_services = request.form.getlist("services")

         
        company.company_name = company_name
        company.services = ",".join(selected_services)

        db.session.commit()

        return redirect(url_for("main.test"))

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

        return redirect(url_for("main.test"))

    return render_template(
        "freelance_creation.html",
         company=freelancer,
        services=services
    )
