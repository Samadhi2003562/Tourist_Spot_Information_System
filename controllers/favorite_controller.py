from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for, flash

from services.favorite_service import FavoriteService
from utils.auth_decorators import login_required


favorite_bp = Blueprint("favorite", __name__)


@favorite_bp.route("/favorites")
@login_required
def favorites_page():
    """
    Shows logged-in user's favorite destinations.
    """

    favorites = FavoriteService.get_user_favorites(
        session.get("user_id")
    )

    return render_template(
        "user/favorites.html",
        title="My Favorites",
        favorites=favorites
    )


@favorite_bp.route("/api/favorites/add", methods=["POST"])
def add_favorite_api():
    """
    AJAX API:
    Adds destination to logged-in user's favorites.
    """

    data = request.get_json()
    destination_id = data.get("destination_id", "")

    result = FavoriteService.add_favorite(
        user_id=session.get("user_id"),
        destination_id=destination_id
    )

    return jsonify(result)


@favorite_bp.route("/favorites/remove/<destination_id>", methods=["POST"])
@login_required
def remove_favorite(destination_id):
    """
    Removes favorite from favorites page.
    """

    result = FavoriteService.remove_favorite(
        user_id=session.get("user_id"),
        destination_id=destination_id
    )

    if result["success"]:
        flash(result["message"], "success")
    else:
        flash(result["message"], "error")

    return redirect(url_for("favorite.favorites_page"))


@favorite_bp.route("/api/favorites/remove", methods=["POST"])
def remove_favorite_api():
    """
    AJAX API:
    Removes favorite from logged-in user's favorites.
    """

    data = request.get_json()
    destination_id = data.get("destination_id", "")

    result = FavoriteService.remove_favorite(
        user_id=session.get("user_id"),
        destination_id=destination_id
    )

    return jsonify(result)