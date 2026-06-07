from app.extensions import db
from app.models.users.user import User, UserRole
from flask import Blueprint, flash, request, render_template, redirect, url_for, session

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
                flash("Email already exists")
                return render_template("signandlog.html")

            if User.query.filter_by(username=username).first():
                flash("Username already exists")
                return render_template("signandlog.html")

            new_user = User(
                email=email,
                password=password,
                username=username,
                role=UserRole.FREELANCER
            )

            db.session.add(new_user)
            db.session.commit()

            session['user_id'] = new_user.id

            return redirect(url_for('main.roles'))

        elif action == "login":

            email = request.form.get('email')
            password = request.form.get('password')

            user = User.query.filter_by(email=email).first()

            if user and user.password == password:

                session['user_id'] = user.id

                return redirect(url_for('main.roles'))

            flash("Invalid email or password")
            return render_template("signandlog.html")

    return render_template("signandlog.html")