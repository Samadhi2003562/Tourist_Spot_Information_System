from flask import Blueprint, render_template, session, redirect, url_for, flash

from services.user_history_service import UserHistoryService
from utils.auth_decorators import login_required


history_bp = Blueprint("history", __name__)


@history_bp.route("/history")
@login_required
def history_page():
    """
    Shows logged-in user's history.
    """

    history_items = UserHistoryService.get_user_history(
        session.get("user_id")
    )

    return render_template(
        "user/history.html",
        title="My History",
        history_items=history_items
    )


@history_bp.route("/history/delete/<history_id>", methods=["POST"])
@login_required
def delete_history_item(history_id):
    """
    Deletes one history item.
    """

    result = UserHistoryService.delete_history_item(
        user_id=session.get("user_id"),
        history_id=history_id
    )

    if result["success"]:
        flash(result["message"], "success")
    else:
        flash(result["message"], "error")

    return redirect(url_for("history.history_page"))


@history_bp.route("/history/clear", methods=["POST"])
@login_required
def clear_history():
    """
    Deletes all history for logged-in user.
    """

    result = UserHistoryService.clear_user_history(
        session.get("user_id")
    )

    if result["success"]:
        flash(result["message"], "success")
    else:
        flash(result["message"], "error")

    return redirect(url_for("history.history_page"))