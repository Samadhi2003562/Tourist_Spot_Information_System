from functools import wraps
from flask import session, redirect, url_for, flash


def login_required(function):
    """
    Decorator Pattern:
    Protects pages that require a logged-in user.
    """

    @wraps(function)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please login first.", "error")
            return redirect(url_for("auth.login"))

        return function(*args, **kwargs)

    return wrapper


def admin_required(function):
    """
    Decorator Pattern:
    Protects admin pages. Only users with role='admin' can access.
    """

    @wraps(function)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please login first.", "error")
            return redirect(url_for("auth.login"))

        if session.get("user_role") != "admin":
            flash("Access denied. Admin users only.", "error")
            return redirect(url_for("home.home"))

        return function(*args, **kwargs)

    return wrapper