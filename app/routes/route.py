from flask import Blueprint, render_template, redirect, url_for, request

main_bp = Blueprint("main", __name__)
auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

@main_bp.route("/")
def home():
    return render_template("Home.html")

@main_bp.route("/signandlog")
def signandlog():
    return render_template("signandlog.html")

@main_bp.route("/contact")
def contact():
    return render_template("contact.html")

@main_bp.route("/test")
def test():
    return render_template("test.html")

# Auth routes
@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        # Process login here
        return redirect(url_for("main.test"))
    return render_template("signandlog.html")

@auth_bp.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        # Process signup here
        return redirect(url_for("main.test"))
    return render_template("signandlog.html")

@auth_bp.route("/logout")
def logout():
    return "Logout"