from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user

from app import db
from app.models.user import User
from app.utils.validators import valid_email, valid_phone, password_strength_error

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/")
def index():
    if current_user.is_authenticated:
        if current_user.is_admin:
            return redirect(url_for("admin.dashboard"))
        return redirect(url_for("shop.dashboard"))
    return redirect(url_for("auth.login"))


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("shop.dashboard"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")

        errors = []
        if not name or len(name) < 2:
            errors.append("Enter your full name.")
        if not valid_email(email):
            errors.append("Enter a valid email address.")
        if not valid_phone(phone):
            errors.append("Enter a 10-digit phone number.")
        pw_err = password_strength_error(password)
        if pw_err:
            errors.append(pw_err)
        if password != confirm:
            errors.append("Passwords do not match.")
        if User.query.filter_by(email=email).first():
            errors.append("An account with this email already exists.")

        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template(
                "auth/register.html",
                form={"name": name, "email": email, "phone": phone},
            )

        user = User(name=name, email=email, phone=phone, is_admin=False)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash("Account created. Please log in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html", form={})


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        if current_user.is_admin:
            return redirect(url_for("admin.dashboard"))
        return redirect(url_for("shop.dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        remember = bool(request.form.get("remember"))

        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            if user.is_admin:
                flash("Admin must use the admin login page.", "warning")
                return redirect(url_for("admin.login"))
            login_user(user, remember=remember)
            flash(f"Welcome back, {user.name}!", "success")
            next_url = request.args.get("next")
            return redirect(next_url or url_for("shop.dashboard"))

        flash("Invalid email or password.", "danger")

    return render_template("auth/login.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))


@auth_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if current_user.is_admin:
        return redirect(url_for("admin.dashboard"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        new_pw = request.form.get("new_password", "")
        current_pw = request.form.get("current_password", "")

        if not name or len(name) < 2:
            flash("Name is required.", "danger")
            return redirect(url_for("auth.profile"))
        if phone and not valid_phone(phone):
            flash("Enter a valid 10-digit phone number.", "danger")
            return redirect(url_for("auth.profile"))

        current_user.name = name
        current_user.phone = phone

        if new_pw:
            if not current_user.check_password(current_pw):
                flash("Current password is incorrect.", "danger")
                return redirect(url_for("auth.profile"))
            pw_err = password_strength_error(new_pw)
            if pw_err:
                flash(pw_err, "danger")
                return redirect(url_for("auth.profile"))
            current_user.set_password(new_pw)
            flash("Password updated.", "success")

        db.session.commit()
        flash("Profile updated.", "success")
        return redirect(url_for("auth.profile"))

    return render_template("auth/profile.html")
