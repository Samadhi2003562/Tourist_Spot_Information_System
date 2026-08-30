from flask import Blueprint, render_template, request, jsonify, session

from services.home_service import HomeService

home_bp = Blueprint("home", __name__)


@home_bp.route("/")
def home():
    """
    Controller:
    Handles the home page request and sends data to the view.
    """

    home_data = HomeService.get_home_page_data(
        user_id=session.get("user_id")
    )

    return render_template(
        "user/home.html",
        title=home_data["title"],
        destinations=home_data["destinations"],
        features=home_data["features"],
        popular_destinations=home_data["popular_destinations"],
        recommended_destinations=home_data["recommended_destinations"]
    )


@home_bp.route("/validate-destination", methods=["POST"])
def validate_destination():
    data = request.get_json()
    destination_name = data.get("destination", "").strip()

    is_valid = HomeService.is_supported_destination(destination_name)

    if is_valid:
        return jsonify({
            "success": True,
            "message": f"{destination_name} is available. Analysis page will be connected next."
        })

    return jsonify({
        "success": False,
        "message": "This destination is not available in the first version."
    })