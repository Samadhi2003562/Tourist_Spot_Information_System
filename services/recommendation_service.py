from collections import defaultdict

from repositories.recommendation_repository import RecommendationRepository
from services.popular_destination_service import PopularDestinationService


class RecommendationService:
    """
    Service Layer:
    Creates personalized destination recommendations using logged-in user behavior.

    Behaviour used:
    - Search history
    - Destination view history
    - Favorite destinations
    """

    @staticmethod
    def normalize_text(value):
        if value is None:
            return ""

        return str(value).strip().lower()

    @staticmethod
    def prepare_destination(destination, score, reason):
        destination["mongo_id"] = str(destination.get("_id"))
        destination["recommendation_score"] = round(score, 2)
        destination["recommendation_reason"] = reason

        return destination

    @staticmethod
    def get_personalized_recommendations(user_id, limit=10):
        if not user_id:
            return []

        try:
            destinations = RecommendationRepository.get_all_destinations()
            history_items = RecommendationRepository.get_user_history(user_id)
            favorite_items = RecommendationRepository.get_user_favorites_with_destinations(user_id)

            category_scores = defaultdict(float)
            district_scores = defaultdict(float)
            interacted_destination_ids = set()
            favorite_destination_ids = set()

            # 1. Learn from favorites
            for favorite in favorite_items:
                destination = favorite.get("destination", {})

                destination_id = str(destination.get("_id", ""))
                category = RecommendationService.normalize_text(destination.get("category", ""))
                district = RecommendationService.normalize_text(destination.get("district", ""))

                if destination_id:
                    favorite_destination_ids.add(destination_id)
                    interacted_destination_ids.add(destination_id)

                if category:
                    category_scores[category] += 6

                if district:
                    district_scores[district] += 3

            # 2. Learn from history
            for item in history_items:
                history_type = item.get("history_type", "")
                destination_id = str(item.get("destination_id", ""))
                category = RecommendationService.normalize_text(item.get("category", ""))
                district = RecommendationService.normalize_text(item.get("district", ""))

                if destination_id:
                    interacted_destination_ids.add(destination_id)

                if history_type == "destination_view":
                    if category:
                        category_scores[category] += 4

                    if district:
                        district_scores[district] += 2

                elif history_type == "search":
                    if category:
                        category_scores[category] += 2

                    if district:
                        district_scores[district] += 1

            has_user_behavior = bool(history_items or favorite_items)

            # If the user has no behavior yet, show popular destinations as fallback
            if not has_user_behavior:
                fallback = PopularDestinationService.get_top_popular_destinations(limit=limit)

                for place in fallback:
                    place["recommendation_reason"] = "Popular among users"
                    place["recommendation_score"] = place.get("popularity_score", 0)

                return fallback[:limit]

            recommendations = []

            for destination in destinations:
                destination_id = str(destination.get("_id", ""))

                # Do not recommend already favorite places
                if destination_id in favorite_destination_ids:
                    continue

                category = RecommendationService.normalize_text(destination.get("category", ""))
                district = RecommendationService.normalize_text(destination.get("district", ""))

                score = 0
                reasons = []

                if category and category_scores.get(category, 0) > 0:
                    score += category_scores[category] * 2
                    reasons.append(f"Because you interacted with {destination.get('category')} places")

                if district and district_scores.get(district, 0) > 0:
                    score += district_scores[district]
                    reasons.append(f"Because you explored places in {destination.get('district')}")

                # Small score if the user already viewed/searched this destination
                if destination_id in interacted_destination_ids:
                    score += 1

                if score > 0:
                    reason = reasons[0] if reasons else "Based on your travel behavior"

                    recommendations.append(
                        RecommendationService.prepare_destination(
                            destination,
                            score,
                            reason
                        )
                    )

            recommendations = sorted(
                recommendations,
                key=lambda item: item.get("recommendation_score", 0),
                reverse=True
            )

            # Fill remaining slots with popular destinations
            if len(recommendations) < limit:
                current_ids = set(str(item.get("_id")) for item in recommendations)
                popular_fallback = PopularDestinationService.get_top_popular_destinations(limit=limit)

                for place in popular_fallback:
                    place_id = str(place.get("_id"))

                    if place_id in current_ids:
                        continue

                    if place_id in favorite_destination_ids:
                        continue

                    place["recommendation_reason"] = "Popular among users"
                    place["recommendation_score"] = place.get("popularity_score", 0)

                    recommendations.append(place)
                    current_ids.add(place_id)

                    if len(recommendations) >= limit:
                        break

            return recommendations[:limit]

        except Exception as error:
            print("Personalized recommendation failed:")
            print(error)
            return []