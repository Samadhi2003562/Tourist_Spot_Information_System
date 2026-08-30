from flask import Blueprint, render_template, request, jsonify, session

from services.nlp_search_service import NLPSearchService
from services.user_history_service import UserHistoryService


search_bp = Blueprint("search", __name__)


@search_bp.route("/search")
def search_page():
    query = request.args.get("query", "")

    return render_template(
        "user/search.html",
        title="AI Destination Search",
        query=query
    )


@search_bp.route("/api/nlp-search", methods=["POST"])
def nlp_search():
    data = request.get_json()

    user_query = data.get("query", "")
    top_k = int(data.get("top_k", 10))

    result = NLPSearchService.search_destinations(
        user_query=user_query,
        top_k=top_k
    )

    # Save search history only for logged-in users
    if session.get("user_id") and user_query:
        results = result.get("results", [])
        top_result = results[0] if results else {}

        UserHistoryService.add_search_history(
            user_id=session.get("user_id"),
            query=user_query,
            language_name=result.get("language_name", "English"),
            results_count=len(results),
            top_result=top_result
        )

    return jsonify(result)