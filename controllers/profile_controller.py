from flask import Blueprint, render_template, request, session, redirect, url_for, flash

from services.user_profile_service import UserProfileService
from utils.auth_decorators import login_required


profile_bp = Blueprint("profile", __name__)


@profile_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile_page():
    user_id = session.get("user_id")

    user = UserProfileService.get_profile(user_id)

    if not user:
        flash("Profile not found. Please login again.", "error")
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        result = UserProfileService.update_profile(
            user_id=user_id,
            form_data=request.form,
            files_data=request.files
        )

        if result["success"]:
            session["user_name"] = request.form.get(
                "full_name",
                session.get("user_name")
            )

            flash(result["message"], "success")
            return redirect(url_for("profile.profile_page"))

        flash(result["message"], "error")

    user = UserProfileService.get_profile(user_id)

    return render_template(
        "user/profile.html",
        title="My Profile",
        user=user
    )


@profile_bp.route("/profile/delete-image", methods=["POST"])
@login_required
def delete_profile_image():
    result = UserProfileService.delete_profile_image(
        session.get("user_id")
    )

    if result["success"]:
        flash(result["message"], "success")
    else:
        flash(result["message"], "error")

    return redirect(url_for("profile.profile_page"))