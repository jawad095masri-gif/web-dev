import json
import os
from datetime import datetime
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from sqlalchemy import func
from werkzeug.utils import secure_filename
from app.extensions import db
from app.meeting import Meeting
from app.models.service import Service
from app.models.users.user import User, UserRole
from app.models.users.company import Companyprofile
from app.models.users.freelance import free_lanceprofile
from app.verification_req import VerificationRequest
from app.tender import Tender
from app.tenderapplication import TenderApplication
from app.saved_tender import SavedTender
from app.review import Review

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_FOLDER = os.path.normpath(os.path.join(BASE_DIR, "..", "..", "static", "uploads", "verification_docs"))
PROFILE_UPLOAD_FOLDER = os.path.normpath(os.path.join(BASE_DIR, "..", "..", "static", "uploads", "profile_pics"))
OFFER_DOCS_FOLDER = os.path.normpath(os.path.join(BASE_DIR, "..", "..", "static", "uploads", "offer_docs"))

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'pdf'}
ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp', 'bmp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def allowed_image(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_IMAGE_EXTENSIONS

DEFAULT_AVATAR = 'uploads/profile_pics/default_profile.png'

def get_avatar_for_user(user_id):
    if not user_id:
        return DEFAULT_AVATAR

    company = Companyprofile.query.filter_by(user_id=user_id).first()
    if company and company.profile_image:
        return company.profile_image

    freelancer = free_lanceprofile.query.filter_by(user_id=user_id).first()
    if freelancer and freelancer.profile_image:
        return freelancer.profile_image

    return DEFAULT_AVATAR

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

    if request.method == "POST":
        user_company = Companyprofile.query.filter_by(user_id=user_id).first() if user_id else None

        if user_company and user_company.verified:
            title = request.form.get("title", "").strip()
            description = request.form.get("description", "").strip()
            budget = request.form.get("budget")
            deadline = request.form.get("deadline")

            new_tender = Tender(
                title=title,
                description=description,
                company_id=user_company.id,
                budget=float(budget) if budget else None,
                deadline=datetime.strptime(deadline, "%Y-%m-%d") if deadline else None,
                status="open"
            )
            db.session.add(new_tender)
            db.session.commit()
            print(f"--- SUCCESS: Tender '{title}' created successfully! ---")
        elif user_company and not user_company.verified:
            flash("Your company must be verified before posting tenders.", "error")
            print(f"--- WARNING: Tender creation failed. Company {user_company.id} is not verified. ---")
        else:
            print(f"--- WARNING: Tender creation failed. User ID {user_id} does not have a Company profile. ---")

        return redirect(url_for("main.profile"))

    query = request.args.get("q", "").strip()
    companies = []
    if query:
        companies = (
            db.session.query(Companyprofile, User)
            .join(User, Companyprofile.user_id == User.id)
            .filter(
                db.or_(
                    Companyprofile.company_name.ilike(f"%{query}%"),
                    User.username.ilike(f"%{query}%")
                )
            )
            .all()
        )

    tenders = []
    my_applications = {}
    user_company = Companyprofile.query.filter_by(user_id=user_id).first() if user_id else None
    
    if not query:
        tenders = Tender.query.filter_by(status="open").order_by(Tender.created_at.desc()).all()

        if user_id:
            applications = TenderApplication.query.filter_by(user_id=user_id).all()
            my_applications = {app.tender_id: app for app in applications}

    return render_template(
        "feed.html",
        query=query,
        companies=companies,
        tenders=tenders,
        my_applications=my_applications,
        user_company=user_company,
        current_user_avatar=get_avatar_for_user(user_id),
    )


@main_bp.route("/tender/<int:tender_id>/offer", methods=["GET", "POST"])
def tender_offer(tender_id):
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("auth.register"))

    tender = Tender.query.get_or_404(tender_id)
    application = TenderApplication.query.filter_by(user_id=user_id, tender_id=tender_id).first()

    user_company = Companyprofile.query.filter_by(user_id=user_id).first()
    verification_required = bool(user_company) and not user_company.verified

    if request.method == "POST":
        if verification_required:
            flash("Your company must be verified before making offers on tenders.", "error")
            return redirect(url_for("main.tender_offer", tender_id=tender_id))

        if not application:
            application = TenderApplication(user_id=user_id, tender_id=tender_id, status="pending")
            db.session.add(application)

        if application.status == "pending":
            proposed_price = request.form.get("proposed_price")
            message = request.form.get("message", "").strip()

            application.proposed_price = float(proposed_price) if proposed_price else None
            application.message = message or None

            if 'document' in request.files:
                file = request.files['document']
                if file and file.filename != '' and allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    unique_filename = f"offer_{tender_id}_{user_id}_{filename}"

                    os.makedirs(OFFER_DOCS_FOLDER, exist_ok=True)

                    file_path = os.path.join(OFFER_DOCS_FOLDER, unique_filename)
                    file.save(file_path)

                    application.document_path = f"uploads/offer_docs/{unique_filename}"

            db.session.commit()

        return redirect(url_for("main.tender_offer", tender_id=tender_id))

    return render_template(
        "tender_offer.html",
        tender=tender,
        application=application,
        verification_required=verification_required,
    )


@main_bp.route("/tender/<int:tender_id>/save", methods=["POST"])
def save_tender(tender_id):
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("auth.register"))

    Tender.query.get_or_404(tender_id)

    existing = SavedTender.query.filter_by(user_id=user_id, tender_id=tender_id).first()
    if not existing:
        db.session.add(SavedTender(user_id=user_id, tender_id=tender_id))
        db.session.commit()
    else:
        db.session.delete(existing)
        db.session.commit()

    return redirect(request.referrer or url_for("main.feed"))


@main_bp.route("/tender/<int:tender_id>/offers")
def tender_offers(tender_id):
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("auth.register"))

    tender = Tender.query.get_or_404(tender_id)

    user_company = Companyprofile.query.filter_by(user_id=user_id).first()
    if not user_company or user_company.id != tender.company_id:
        return "Not authorized to view offers for this tender", 403

    applications = (
        TenderApplication.query
        .filter_by(tender_id=tender_id)
        .order_by(TenderApplication.created_at.desc())
        .all()
    )

    offers = []
    for application in applications:
        applicant = User.query.get(application.user_id)
        applicant_company = Companyprofile.query.filter_by(user_id=application.user_id).first()
        applicant_freelancer = free_lanceprofile.query.filter_by(user_id=application.user_id).first()
        offers.append({
            "application": application,
            "applicant": applicant,
            "company": applicant_company,
            "freelancer": applicant_freelancer,
        })

    return render_template("tender_offers.html", tender=tender, offers=offers)


@main_bp.route("/tender/<int:tender_id>/application/<int:application_id>/accept", methods=["POST"])
def accept_application(tender_id, application_id):
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("auth.register"))

    tender = Tender.query.get_or_404(tender_id)

    user_company = Companyprofile.query.filter_by(user_id=user_id).first()
    if not user_company or user_company.id != tender.company_id:
        return "Not authorized to manage bids for this tender", 403

    application = TenderApplication.query.filter_by(id=application_id, tender_id=tender_id).first_or_404()

    application.status = "accepted"
    tender.status = "in_progress"

    TenderApplication.query.filter(
        TenderApplication.tender_id == tender_id,
        TenderApplication.id != application_id,
    ).update({"status": "rejected"})

    db.session.commit()

    return redirect(url_for("main.tender_offers", tender_id=tender_id))


@main_bp.route("/company/<int:company_id>")
def company_profile(company_id):
    company = Companyprofile.query.get_or_404(company_id)
    company_user = User.query.get(company.user_id)

    service_ids = []
    if company.services:
        service_ids = [int(x) for x in str(company.services).split(",") if x.strip().isdigit()]

    services = Service.query.filter(Service.id.in_(service_ids)).all() if service_ids else []

    raw_reviews = (
        Review.query
        .filter_by(reviewee_id=company.user_id)
        .order_by(Review.created_at.desc())
        .all()
    )
    reviews = [
        {"review": r, "reviewer_company": Companyprofile.query.filter_by(user_id=r.reviewer_id).first()}
        for r in raw_reviews
    ]
    review_count = len(raw_reviews)
    avg_rating = round(sum(r.rating for r in raw_reviews) / review_count, 1) if review_count else None

    user_id = session.get("user_id")
    user_company = Companyprofile.query.filter_by(user_id=user_id).first() if user_id else None
    can_review = bool(user_company) and user_id != company.user_id
    my_review = Review.query.filter_by(reviewer_id=user_id, reviewee_id=company.user_id).first() if user_id else None

    tenders = (
        Tender.query
        .filter_by(company_id=company.id)
        .order_by(Tender.created_at.desc())
        .all()
    )

    my_applications = {}
    if user_id and tenders:
        applications = (
            TenderApplication.query
            .filter(TenderApplication.user_id == user_id)
            .filter(TenderApplication.tender_id.in_([t.id for t in tenders]))
            .all()
        )
        my_applications = {app.tender_id: app for app in applications}

    return render_template(
        "view_company.html",
        company=company,
        company_user=company_user,
        services=services,
        reviews=reviews,
        review_count=review_count,
        avg_rating=avg_rating,
        can_review=can_review,
        my_review=my_review,
        tenders=tenders,
        user_company=user_company,
        my_applications=my_applications,
    )


@main_bp.route("/company/<int:company_id>/review", methods=["POST"])
def review_company(company_id):
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("auth.register"))

    company = Companyprofile.query.get_or_404(company_id)

    reviewer_company = Companyprofile.query.filter_by(user_id=user_id).first()
    if not reviewer_company or user_id == company.user_id:
        return redirect(url_for("main.company_profile", company_id=company_id))

    rating = request.form.get("rating", type=int)
    comment = request.form.get("comment", "").strip()

    if rating and 1 <= rating <= 5:
        review = Review.query.filter_by(reviewer_id=user_id, reviewee_id=company.user_id).first()
        if review:
            review.rating = rating
            review.comment = comment or None
        else:
            review = Review(
                rating=rating,
                comment=comment or None,
                reviewer_id=user_id,
                reviewee_id=company.user_id,
            )
            db.session.add(review)

        db.session.commit()

    return redirect(url_for("main.company_profile", company_id=company_id))


@main_bp.route("/feed/profile", methods=["GET", "POST"])
def profile():
    user_id = session.get("user_id")
    user = User.query.get(user_id) if user_id else None
    user_company = Companyprofile.query.filter_by(user_id=user_id).first() if user_id else None
    user_freelancer = free_lanceprofile.query.filter_by(user_id=user_id).first() if user_id else None

    if request.method == "POST" and (user_company or user_freelancer):
        action = request.form.get("action")

        if action == "Save":
            if user_company:
                user_company.phone = request.form.get("phone", user_company.phone)
                user_company.linked_in = request.form.get("linkedin", user_company.linked_in)
                user_company.website = request.form.get("website", user_company.website)
                user_company.github = request.form.get("github", user_company.github)

                services_json = request.form.get("services")
                if services_json:
                    try:
                        parsed_ids = json.loads(services_json)
                        user_company.services = ",".join([str(id_val) for id_val in parsed_ids if str(id_val).isdigit()])
                    except json.JSONDecodeError:
                        pass
            elif user_freelancer:
                user_freelancer.name = request.form.get("freelancer_name", user_freelancer.name)
                user_freelancer.skill = request.form.get("skill", user_freelancer.skill)
                user_freelancer.portfolio_link = request.form.get("portfolio_link", user_freelancer.portfolio_link)

            if 'profile_image' in request.files:
                file = request.files['profile_image']
                if file and file.filename != '':
                    if allowed_image(file.filename):
                        filename = secure_filename(file.filename)
                        unique_filename = f"avatar_{user_id}_{filename}"

                        os.makedirs(PROFILE_UPLOAD_FOLDER, exist_ok=True)

                        file_path = os.path.join(PROFILE_UPLOAD_FOLDER, unique_filename)
                        file.save(file_path)

                        image_path = f"uploads/profile_pics/{unique_filename}"
                        if user_company:
                            user_company.profile_image = image_path
                        if user_freelancer:
                            user_freelancer.profile_image = image_path
                    else:
                        flash(
                            "That image format isn't supported. Please upload a PNG, JPG, GIF, WEBP or BMP file.",
                            "error",
                        )

            db.session.commit()
            return redirect(url_for("main.profile"))

    service_ids = []
    if user_company and user_company.services:
        service_ids = [int(x) for x in str(user_company.services).split(",") if x.strip().isdigit()]
 
    services = []
    if service_ids:
        services = Service.query.filter(Service.id.in_(service_ids)).all()

    all_master_services = Service.query.all()

    tenders = []
    if user_company:
        tenders = Tender.query.filter_by(company_id=user_company.id).order_by(Tender.created_at.desc()).all()

    received_reviews = []
    review_count = 0
    avg_rating = None
    if user_id:
        raw_reviews = (
            Review.query
            .filter_by(reviewee_id=user_id)
            .order_by(Review.created_at.desc())
            .all()
        )
        received_reviews = [
            {"review": r, "reviewer_company": Companyprofile.query.filter_by(user_id=r.reviewer_id).first()}
            for r in raw_reviews
        ]
        review_count = len(raw_reviews)
        avg_rating = round(sum(r.rating for r in raw_reviews) / review_count, 1) if review_count else None

    if user_company:
        avatar_image = user_company.profile_image or 'uploads/profile_pics/default_profile.png'
        display_name = user_company.company_name
    elif user_freelancer:
        avatar_image = user_freelancer.profile_image or 'uploads/profile_pics/default_profile.png'
        display_name = user_freelancer.name or (user.username if user else '')
    else:
        avatar_image = 'uploads/profile_pics/default_profile.png'
        display_name = user.username if user else ''

    return render_template(
        "profile.html",
        user=user,
        company=user_company,
        freelancer=user_freelancer,
        avatar_image=avatar_image,
        display_name=display_name,
        services=services,
        all_master_services=all_master_services,
        tenders=tenders,
        received_reviews=received_reviews,
        review_count=review_count,
        avg_rating=avg_rating,
    )


@main_bp.route("/verification-portal", methods=["GET", "POST"])
def verification_portal():
    user_id = session.get("user_id")
    if not user_id:
        return "Not logged in", 401

    company = Companyprofile.query.filter_by(user_id=user_id).first()
    if not company:
        return "Company profile required for this verification type.", 403

    if request.method == "POST":
        if 'document_photo' not in request.files:
            return "No file selected", 400
            
        file = request.files['document_photo']
        message_text = request.form.get("message", "")

        if file.filename == '':
            return "No file selected", 400

        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            unique_filename = f"comp_{company.id}_{filename}"
            
            os.makedirs(UPLOAD_FOLDER, exist_ok=True)
            
            file_path = os.path.join(UPLOAD_FOLDER, unique_filename)
            file.save(file_path)

            verification_request = VerificationRequest.query.filter_by(company_id=company.id).first()
            if verification_request:
                verification_request.document_photo = f"uploads/verification_docs/{unique_filename}"
                verification_request.message = message_text
                verification_request.status = "pending"
            else:
                verification_request = VerificationRequest(
                    company_id=company.id,
                    document_photo=f"uploads/verification_docs/{unique_filename}",
                    message=message_text,
                    status="pending"
                )
                db.session.add(verification_request)

            db.session.commit()

            return redirect(url_for("main.profile"))

    return render_template("verification_apply.html")


@main_bp.route('/search/users', methods=['GET'])
def search_users():
    query = request.args.get('q', '').strip()
    results = []
    if query:
        results = User.query.filter(User.username.ilike(f'%{query}%')).all()
    return render_template(
        'search_profile.html',
        query=query,
        results=results,
        current_user_avatar=get_avatar_for_user(session.get("user_id")),
    )


@main_bp.route('/user/click/<int:user_id>', methods=['GET'])
def record_profile_click(user_id):
    session['last_clicked_user_id'] = user_id
    
    user = User.query.get(user_id)
    if user is None:
        pass
        
    company = Companyprofile.query.filter_by(user_id=user.id).first()
    freelancer = free_lanceprofile.query.filter_by(user_id=user.id).first()
     
    return render_template(
        'view_profile.html', 
        user=user, 
        company=company, 
        freelancer=freelancer
    )


@main_bp.route('/saved-tenders')
def saved_tenders():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("auth.register"))
    
    user_saved = SavedTender.query.filter_by(user_id=user_id).order_by(SavedTender.created_at.desc()).all()
    
    for saved in user_saved:
        saved.tender = Tender.query.get(saved.tender_id)

    return render_template('saved_tender.html', saved_tenders=user_saved)


@main_bp.route('/applications')
def my_applications_page():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("auth.register"))

    applications = (
        TenderApplication.query
        .filter_by(user_id=user_id)
        .order_by(TenderApplication.created_at.desc())
        .all()
    )

    return render_template('applications.html', applications=applications)
from datetime import datetime

@main_bp.route("/company/<int:company_id>/schedule-meeting", methods=["POST"])
def schedule_meeting(company_id):
    user_id = session.get("user_id")
    if not user_id:
        flash("You must be logged in to schedule a meeting.", "error")
        return redirect(url_for("auth.register"))

    receiver_company = Companyprofile.query.get_or_404(company_id)
    sender_company = Companyprofile.query.filter_by(user_id=user_id).first()
    
    if not sender_company:
        flash("You must create a company profile before scheduling a meeting.", "error")
        return redirect(url_for("main.company_setup"))
 
    if sender_company.id == receiver_company.id:
        flash("You cannot schedule a meeting with your own company.", "error")
        return redirect(url_for("main.company_profile", company_id=company_id))
 
    meeting_title = request.form.get("meeting_title", "").strip()
    meeting_date = request.form.get("meeting_date")
    meeting_time = request.form.get("meeting_time")
    meeting_topic = request.form.get("meeting_topic", "").strip()

    if not meeting_title or not meeting_date or not meeting_time or not meeting_topic:
        flash("All meeting fields are required.", "error")
        return redirect(url_for("main.company_profile", company_id=company_id))

    datetime_str = f"{meeting_date} {meeting_time}"
    parsed_scheduled_time = datetime.strptime(datetime_str, "%Y-%m-%d %H:%M")

    new_meeting = Meeting(
        title=meeting_title,
        description=meeting_topic,
        scheduled_time=parsed_scheduled_time,
        sender_id=sender_company.id,        
        receiver_id=receiver_company.id,     
        status="pending"
    )
    
    db.session.add(new_meeting)
    db.session.commit()
    
    flash("Meeting requested successfully!", "success")
    return redirect(url_for("main.company_profile", company_id=company_id))
@main_bp.route("/meetings", methods=["GET"])
def view_meetings():
    user_id = session.get("user_id")
    if not user_id:
        flash("You must be logged in to view your meetings.", "error")
        return redirect(url_for("auth.register"))

    current_company = Companyprofile.query.filter_by(user_id=user_id).first()
    if not current_company:
        flash("You must create a company profile to view meetings.", "error")
        return redirect(url_for("main.company_setup"))

    pending_meetings = Meeting.query.filter_by(
        receiver_id=current_company.id, 
        status="pending"
    ).all()

    approved_meetings = Meeting.query.filter(
        (Meeting.status == "accepted") & 
        ((Meeting.sender_id == current_company.id) | (Meeting.receiver_id == current_company.id))
    ).order_by(Meeting.scheduled_time.asc()).all()

    return render_template(
        "meetings.html", 
        pending_meetings=pending_meetings, 
        approved_meetings=approved_meetings,
        current_company_id=current_company.id
    )


@main_bp.route("/meeting/<int:meeting_id>/respond/<string:action>", methods=["POST"])
def respond_meeting(meeting_id, action):
    user_id = session.get("user_id")
    if not user_id:
        flash("You must be logged in to perform this action.", "error")
        return redirect(url_for("auth.register"))

    current_company = Companyprofile.query.filter_by(user_id=user_id).first()
    meeting = Meeting.query.get_or_404(meeting_id)

    if meeting.receiver_id != current_company.id:
        flash("You are not authorized to respond to this meeting request.", "error")
        return redirect(url_for("main.view_meetings"))

    if action == "accept":
        meeting.status = "accepted"
        flash("Meeting request accepted and confirmed!", "success")
    elif action == "reject":
        meeting.status = "rejected"
        flash("Meeting request declined.", "success")
    else:
        flash("Invalid action requested.", "error")

    db.session.commit()
    return redirect(url_for("main.view_meetings"))
# @main_bp.route('/news')
# def news():
#     top_rated = Companyprofile.query.filter(Companyprofile.rating != None)\
#                                     .order_by(Companyprofile.rating.desc()).limit(5).all()

#     most_active = db.session.query(Companyprofile, func.count(Tender.id).label('tender_count'))\
#         .outerjoin(Tender, Companyprofile.id == Tender.company_id)\
#         .group_by(Companyprofile.id)\
#         .order_by(func.count(Tender.id).desc())\
#         .limit(5).all()

#     high_approval = db.session.query(Companyprofile, func.count(TenderApplication.id).label('app_count'))\
#         .outerjoin(Tender, Companyprofile.id == Tender.company_id)\
#         .outerjoin(TenderApplication, Tender.id == TenderApplication.tender_id)\
#         .filter((TenderApplication.status == 'accepted') | (TenderApplication.status == None))\
#         .group_by(Companyprofile.id)\
#         .order_by(func.count(TenderApplication.id).desc())\
#         .limit(5).all()
        
#     return render_template('news.html', 
#                            top_rated=top_rated, 
#                            most_active=most_active, 
#                            high_approval=high_approval)