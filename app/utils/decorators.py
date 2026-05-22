from functools import wraps
from flask import abort, redirect, url_for, flash
from flask_login import current_user


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not current_user.is_authenticated:
            return redirect(url_for("admin.login"))
        if not current_user.is_admin:
            abort(403)
        return view(*args, **kwargs)
    return wrapped


def customer_required(view):
    """Only non-admin logged-in users (regular customers)."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not current_user.is_authenticated:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("auth.login"))
        if current_user.is_admin:
            flash("Switch to a customer account to shop.", "info")
            return redirect(url_for("admin.dashboard"))
        return view(*args, **kwargs)
    return wrapped
