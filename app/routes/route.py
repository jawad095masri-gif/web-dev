from flask import Blueprint, render_template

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
