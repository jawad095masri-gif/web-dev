from flask import Blueprint, render_template
from app.models.users.user import User
from app.models.users.company import Companyprofile
from app.models.service import Service
from app.tender import Tender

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