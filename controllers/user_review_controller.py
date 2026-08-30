from flask import Blueprint, render_template, request, session, redirect, url_for, flash

from repositories.user_review_repository import UserReviewRepository
from services.user_review_service import UserReviewService
from utils.auth_decorators import login_required


user_review_bp = Blueprint("user_review", __name__)


@user_review_bp.route("/destination/<destination_id>/reviews")
def destination_reviews_page(destination_id):
    destination, reviews, summary = UserReviewService.get_destination_reviews(destination_id)

    if not destination:
        flash("Destination not found.", "error")
        return redirect(url_for("search.search_page"))

    return render_template(
        "user/destination_reviews.html",
        title=f"{destination.get('destination_name', 'Destination')} Reviews",
        destination=destination,
        reviews=reviews,
        summary=summary
    )


@user_review_bp.route("/destination/<destination_id>/reviews/add", methods=["POST"])
@login_required
def add_destination_review(destination_id):
    result = UserReviewService.add_review(
        user_id=session.get("user_id"),
        destination_id=destination_id,
        form_data=request.form
    )

    if result["success"]:
        flash(result["message"], "success")
    else:
        flash(result["message"], "error")

    return redirect(
        url_for("user_review.destination_reviews_page", destination_id=destination_id)
    )


@user_review_bp.route("/reviews/delete/<review_id>", methods=["POST"])
@login_required
def delete_destination_review(review_id):
    existing_review = UserReviewRepository.get_review_by_id(review_id)

    if not existing_review:
        flash("Review not found.", "error")
        return redirect(url_for("home.home"))

    destination_id = str(existing_review.get("destination_id"))

    result = UserReviewService.delete_review(
        review_id=review_id,
        current_user_id=session.get("user_id"),
        current_user_role=session.get("user_role")
    )

    if result["success"]:
        flash(result["message"], "success")
    else:
        flash(result["message"], "error")

    return redirect(
        url_for("user_review.destination_reviews_page", destination_id=destination_id)
    )