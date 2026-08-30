from flask import Blueprint, render_template, request, redirect, url_for, flash, session

from services.auth_service import AuthService


auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/signup", methods=["GET", "POST"])
def signup():
    """
    Controller:
    Displays signup page and handles signup form submission.
    """

    if request.method == "POST":
        full_name = request.form.get("full_name", "")
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        result = AuthService.signup_user(
            full_name,
            email,
            password,
            confirm_password
        )

        if result["success"]:
            session["user_id"] = result["user_id"]
            session["user_name"] = result["full_name"]
            session["user_email"] = result["email"]
            session["user_role"] = "user"

            flash("Signup successful. Welcome to SL Tourism AI.", "success")
            return redirect(url_for("home.home"))

        flash(result["message"], "error")
        return render_template("user/signup.html")

    return render_template("user/signup.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """
    Controller:
    Checks email and password.
    Then checks role.
    Admin users go to admin dashboard.
    Normal users go to home page.
    """

    if request.method == "POST":
        email = request.form.get("email", "")
        password = request.form.get("password", "")

        result = AuthService.login_user(email, password)

        if result["success"]:
            session["user_id"] = result["user_id"]
            session["user_name"] = result["full_name"]
            session["user_email"] = result["email"]
            session["user_role"] = result["role"]

            if result["role"] == "admin":
                flash("Admin login successful.", "success")
                return redirect(url_for("admin.dashboard"))

            flash("Login successful.", "success")
            return redirect(url_for("home.home"))

        flash(result["message"], "error")
        return render_template("user/login.html")

    return render_template("user/login.html")


@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    """
    Controller:
    Displays forgot password page and creates a password reset link.
    """

    reset_link = None

    if request.method == "POST":
        email = request.form.get("email", "")

        result = AuthService.create_password_reset(email)

        if result["success"]:
            reset_link = url_for(
                "auth.reset_password",
                token=result["token"],
                _external=True
            )

            flash(result["message"], "success")

        else:
            flash(result["message"], "error")

    return render_template(
        "user/forgot_password.html",
        reset_link=reset_link
    )


@auth_bp.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    """
    Controller:
    Displays reset password page and handles new password submission.
    """

    token_result = AuthService.validate_reset_token(token)

    if not token_result["success"]:
        flash(token_result["message"], "error")
        return redirect(url_for("auth.forgot_password"))

    if request.method == "POST":
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        result = AuthService.reset_password(
            token,
            password,
            confirm_password
        )

        if result["success"]:
            flash(result["message"], "success")
            return redirect(url_for("auth.login"))

        flash(result["message"], "error")

    return render_template(
        "user/reset_password.html",
        token=token
    )


@auth_bp.route("/logout")
def logout():
    """
    Controller:
    Logs out the current user.
    """

    session.clear()
    flash("You have logged out successfully.", "success")

    return redirect(url_for("home.home"))