
from flask import Blueprint, render_template,request,url_for, redirect
from app.models.users.user import User
from app.models.users.company import Companyprofile
from app.models.service import Service
from app.tender import Tender
from app.extensions import db

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")
@admin_bp.route("/")
def dashboard():

    total_users = User.query.count()
    total_companies = Companyprofile.query.count()
    total_services = Service.query.count()
    pending_tenders = Tender.query.filter_by(status="pending").count()

    return render_template(
        "admin_pannel/dashboard.html",
        total_users=total_users,
        total_companies=total_companies,
        total_services=total_services,
        pending_tenders=pending_tenders
    )
@admin_bp.route("/services", methods=["GET", "POST"])
def services_control():

    # ADD SERVICE (POST)
    if request.method == "POST":
        service_name = request.form.get("service_name")

        if service_name:
            new_service = Service(name=service_name)
            db.session.add(new_service)
            db.session.commit()

        return redirect(url_for("admin.services_control"))

    # VIEW SERVICES (GET)
    services = Service.query.all()

    return render_template(
        "admin_pannel/service_control.html",
        services=services
    )