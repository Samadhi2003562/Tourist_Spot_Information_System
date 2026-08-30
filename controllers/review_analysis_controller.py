from flask import Blueprint, render_template, request, jsonify

from services.sentiment_model_service import SentimentModelService


review_analysis_bp = Blueprint("review_analysis", __name__)


@review_analysis_bp.route("/review-analysis")
def review_analysis_page():
    return render_template(
        "user/review_analysis.html",
        title="AI Review Sentiment Analysis"
    )


@review_analysis_bp.route("/api/review-analysis", methods=["POST"])
def analyze_review_api():
    data = request.get_json()

    review_text = data.get("review_text", "")

    result = SentimentModelService.analyze_reviews(review_text)

    return jsonify(result)


@review_analysis_bp.route("/api/review-analysis/single", methods=["POST"])
def analyze_single_review_api():
    data = request.get_json()

    review_text = data.get("review_text", "")

    result = SentimentModelService.predict_sentiment(review_text)

    return jsonify(result)