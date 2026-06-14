
from flask import Blueprint, render_template,request,url_for, redirect
from app.models.users.user import User
from app.models.users.company import Companyprofile
from app.models.service import Service
from app.tender import Tender
from app.extensions import db
from app.verification_req import VerificationRequest 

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
@admin_bp.route("/verifications", methods=["GET", "POST"])
def verifications():
    if request.method == "POST":
        request_id = request.form.get("company_id")
        action = request.form.get("action")
        verification_req = VerificationRequest.query.get(request_id)

        if verification_req:
            company = Companyprofile.query.get(verification_req.company_id)
            if company:
                if action == "approve":
                    verification_req.status = "approved"
                    company.verified = True
                elif action == "reject":
                    verification_req.status = "rejected"
                    company.verified = False
                elif action == "revoke":
                    verification_req.status = "pending"
                    company.verified = False
                db.session.commit()
        return redirect(url_for("admin.verifications"))

    pending_companies = VerificationRequest.query.filter_by(status="pending").all()
    verified_companies = VerificationRequest.query.filter_by(status="approved").all()
    rejected_companies = VerificationRequest.query.filter_by(status="rejected").all()

    return render_template(
        "admin_pannel/verification.html",
        pending_companies=pending_companies,
        verified_companies=verified_companies,
        rejected_companies=rejected_companies,
        Companyprofile=Companyprofile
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

    
    services = Service.query.all()

    return render_template(
        "admin_pannel/service_control.html",
        services=services
    )