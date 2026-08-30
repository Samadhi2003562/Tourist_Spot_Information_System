from flask import Blueprint, render_template, redirect, url_for, flash, session

from services.destination_detail_service import DestinationDetailService
from services.user_history_service import UserHistoryService


destination_bp = Blueprint("destination", __name__)


@destination_bp.route("/destination/<destination_id>")
def destination_detail(destination_id):
    """
    Shows full detail page for one tourist destination.
    Only logged-in users can open this page.
    """

    if not session.get("user_id"):
        flash("Please login to view full destination details.", "error")
        return redirect(url_for("auth.login"))

    destination = DestinationDetailService.get_destination_detail(destination_id)

    if not destination:
        flash("Destination not found.", "error")
        return redirect(url_for("search.search_page"))

    UserHistoryService.add_destination_view_history(
        user_id=session.get("user_id"),
        destination=destination
    )

    return render_template(
        "user/destination_detail.html",
        title=destination.get("destination_name", "Destination Details"),
        destination=destination
    )