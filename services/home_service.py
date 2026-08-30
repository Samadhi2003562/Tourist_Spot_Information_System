from services.popular_destination_service import PopularDestinationService
from services.recommendation_service import RecommendationService

class HomeService:
    """
    Service Layer Pattern:
    Business logic for the home page is handled here.
    """

    @staticmethod
    def get_home_page_data(user_id=None):
        destinations = [
            {
                "name": "Sigiriya",
                "location": "Central Province",
                "category": "Cultural Heritage",
                "icon": "🏛️"
            },
            {
                "name": "Galle Fort",
                "location": "Southern Province",
                "category": "UNESCO Heritage",
                "icon": "🌊"
            },
            {
                "name": "Temple of the Tooth",
                "location": "Kandy",
                "category": "Religious and Cultural Site",
                "icon": "🙏"
            },
            {
                "name": "Ella",
                "location": "Uva Province",
                "category": "Nature and Hiking",
                "icon": "⛰️"
            },
            {
                "name": "Yala National Park",
                "location": "Southern and Uva Provinces",
                "category": "Wildlife",
                "icon": "🐆"
            },
            {
                "name": "Udawalawe National Park",
                "location": "Sabaragamuwa Province",
                "category": "Wildlife",
                "icon": "🐘"
            },
            {
                "name": "Nuwara Eliya",
                "location": "Central Province",
                "category": "Hill Country",
                "icon": "🍃"
            },
            {
                "name": "Bentota Beach",
                "location": "Southern Province",
                "category": "Beach",
                "icon": "🏖️"
            },
            {
                "name": "Anuradhapura",
                "location": "North Central Province",
                "category": "Ancient City",
                "icon": "🛕"
            },
            {
                "name": "Polonnaruwa",
                "location": "North Central Province",
                "category": "Ancient Kingdom",
                "icon": "🏺"
            }
        ]

        features = [
            {
                "icon": "🔎",
                "title": "Destination Search",
                "description": "Users can search Sri Lankan tourist destinations quickly using a simple web-based interface."
            },
            {
                "icon": "📍",
                "title": "Tourist Spot Information",
                "description": "The system displays location, entry fees, opening hours, best visiting time, description, and travel tips."
            },
            {
                "icon": "🤖",
                "title": "AI Sentiment Analysis",
                "description": "Tourist reviews are classified as Positive, Neutral, or Negative using AI-powered NLP."
            },
            {
                "icon": "📊",
                "title": "Dashboard Visualization",
                "description": "The dashboard shows sentiment percentages, review samples, charts, keywords, and final verdict."
            }
        ]

        popular_destinations = PopularDestinationService.get_top_popular_destinations(limit=10)



        recommended_destinations = []

        if user_id:
            recommended_destinations = RecommendationService.get_personalized_recommendations(
                user_id=user_id,
                limit=10
            )

        return {
            "title": "Tourist Spot Information and Review Analysis System",
            "destinations": destinations,
            "features": features,
            "popular_destinations": popular_destinations,
            "recommended_destinations": recommended_destinations
        }

    @staticmethod
    def is_supported_destination(destination_name):
        supported_destinations = [
            "sigiriya",
            "galle fort",
            "temple of the tooth",
            "ella",
            "yala national park",
            "udawalawe national park",
            "nuwara eliya",
            "bentota beach",
            "anuradhapura",
            "polonnaruwa"
        ]

        return destination_name.lower() in supported_destinations