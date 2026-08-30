from datetime import datetime
from bson.objectid import ObjectId

from repositories.user_review_repository import UserReviewRepository
from repositories.destination_repository import DestinationRepository
from repositories.user_repository import UserRepository
from services.sentiment_model_service import SentimentModelService


class UserReviewService:
    """
    Service Layer:
    Handles user review posting, AI sentiment detection, review deletion,
    and review chart summary.
    """

    @staticmethod
    def clean_value(value):
        if value is None:
            return ""

        return str(value).strip()

    @staticmethod
    def get_destination(destination_id):
        return DestinationRepository.get_destination_by_id(destination_id)

    @staticmethod
    def add_review(user_id, destination_id, form_data):
        if not user_id:
            return {
                "success": False,
                "message": "Please login before posting a review."
            }

        destination = DestinationRepository.get_destination_by_id(destination_id)

        if not destination:
            return {
                "success": False,
                "message": "Destination not found."
            }

        user = UserRepository.get_user_by_id(user_id)

        if not user:
            return {
                "success": False,
                "message": "User not found. Please login again."
            }

        review_text = UserReviewService.clean_value(form_data.get("review_text"))

        if not review_text:
            return {
                "success": False,
                "message": "Review text is required."
            }

        if len(review_text) < 5:
            return {
                "success": False,
                "message": "Review is too short."
            }

        try:
            sentiment_result = SentimentModelService.predict_sentiment(review_text)

            if not sentiment_result.get("success"):
                return {
                    "success": False,
                    "message": sentiment_result.get("message", "AI sentiment prediction failed.")
                }

        except Exception as error:
            return {
                "success": False,
                "message": f"AI sentiment model error: {str(error)}"
            }

        review_document = {
            "user_id": ObjectId(user_id),
            "destination_id": ObjectId(destination_id),
            "destination_name": destination.get("destination_name", ""),
            "user_name": user.get("full_name", ""),
            "user_email": user.get("email", ""),
            "review_text": review_text,
            "sentiment": sentiment_result.get("sentiment", "neutral"),
            "confidence": sentiment_result.get("confidence", 0),
            "probabilities": sentiment_result.get("probabilities", {}),
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }

        UserReviewRepository.insert_review(review_document)
        UserReviewRepository.create_indexes()

        return {
            "success": True,
            "message": "Review posted successfully. AI sentiment has been detected."
        }

    @staticmethod
    def get_destination_reviews(destination_id):
        destination = DestinationRepository.get_destination_by_id(destination_id)

        if not destination:
            return None, [], {}

        reviews = UserReviewRepository.get_reviews_by_destination(destination_id)

        summary = UserReviewService.build_review_summary(reviews)

        return destination, reviews, summary

    @staticmethod
    def build_review_summary(reviews):
        total_reviews = len(reviews)

        sentiment_counts = {
            "positive": 0,
            "neutral": 0,
            "negative": 0
        }

        total_confidence = 0

        for review in reviews:
            sentiment = review.get("sentiment", "neutral")

            if sentiment not in sentiment_counts:
                sentiment = "neutral"

            sentiment_counts[sentiment] += 1
            total_confidence += float(review.get("confidence", 0))

        if total_reviews == 0:
            return {
                "total_reviews": 0,
                "sentiment_counts": sentiment_counts,
                "sentiment_percentages": {
                    "positive": 0,
                    "neutral": 0,
                    "negative": 0
                },
                "average_confidence": 0,
                "final_sentiment": "neutral",
                "chart_neutral_end": 0
            }

        sentiment_percentages = {
            sentiment: round((count / total_reviews) * 100, 2)
            for sentiment, count in sentiment_counts.items()
        }

        final_sentiment = max(
            sentiment_counts,
            key=sentiment_counts.get
        )

        average_confidence = round(total_confidence / total_reviews, 2)

        chart_neutral_end = round(
            sentiment_percentages["positive"] + sentiment_percentages["neutral"],
            2
        )

        return {
            "total_reviews": total_reviews,
            "sentiment_counts": sentiment_counts,
            "sentiment_percentages": sentiment_percentages,
            "average_confidence": average_confidence,
            "final_sentiment": final_sentiment,
            "chart_neutral_end": chart_neutral_end
        }

    @staticmethod
    def delete_review(review_id, current_user_id, current_user_role):
        if not current_user_id:
            return {
                "success": False,
                "message": "Please login first."
            }

        review = UserReviewRepository.get_review_by_id(review_id)

        if not review:
            return {
                "success": False,
                "message": "Review not found."
            }

        is_owner = str(review.get("user_id")) == str(current_user_id)
        is_admin = current_user_role == "admin"

        if not is_owner and not is_admin:
            return {
                "success": False,
                "message": "You can only delete your own review."
            }

        UserReviewRepository.delete_review(review_id)

        return {
            "success": True,
            "message": "Review deleted successfully."
        }