from app.extensions import db
from app.models.users.user import User, UserRole
from flask import Blueprint, flash, request, render_template, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/signandlog', methods=['GET', 'POST'])
def register():

    if request.method == "POST":

        action = request.form.get("action")

        if action == "register":

            email = request.form.get('email')
            password = request.form.get('password')
            username = request.form.get('username')

            if User.query.filter_by(email=email).first():
                flash("Email already exists", "error")
                return render_template("signandlog.html", active_tab="signup", email=email, username=username)

            if User.query.filter_by(username=username).first():
                flash("Username already exists", "error")
                return render_template("signandlog.html", active_tab="signup", email=email, username=username)

            new_user = User(
                email=email,
                password=generate_password_hash(password),
                username=username,
                role=UserRole.FREELANCER
            )

            db.session.add(new_user)
            db.session.commit()

            session['user_id'] = new_user.id

            # Keep registration going to role choice so new users can configure their profile
            return redirect(url_for('main.roles'))

        elif action == "login":

            email = request.form.get('email')
            password = request.form.get('password')

            user = User.query.filter_by(email=email).first()

            if user and check_password_hash(user.password, password):

                session['user_id'] = user.id

                # FIXED: Redirect directly to the feed blueprint endpoint here
                return redirect(url_for('main.feed'))

            flash("Invalid email or password", "error")
            return render_template("signandlog.html", active_tab="login", email=email)

    return render_template("signandlog.html")