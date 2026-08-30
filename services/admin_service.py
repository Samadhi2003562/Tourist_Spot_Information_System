from utils.db import MongoDBConnection


class AdminService:
    """
    Service Layer:
    Handles admin dashboard business logic.
    """

    @staticmethod
    def get_dashboard_data():
        database = MongoDBConnection.get_database()

        if database is None:
            return {
                "total_users": 0,
                "total_admins": 0,
                "total_destinations": 0,
                "total_categories": 0,
                "total_reviews": 0,
                "recent_users": []
            }

        users_collection = database["users"]
        destinations_collection = database["destinations"]
        categories_collection = database["categories"]
        reviews_collection = database["reviews"]

        total_users = users_collection.count_documents({})
        total_admins = users_collection.count_documents({"role": "admin"})
        total_destinations = destinations_collection.count_documents({})
        total_categories = categories_collection.count_documents({})
        total_reviews = reviews_collection.count_documents({})

        recent_users_cursor = users_collection.find(
            {},
            {
                "full_name": 1,
                "email": 1,
                "role": 1,
                "created_at": 1
            }
        ).sort("created_at", -1).limit(5)

        recent_users = list(recent_users_cursor)

        return {
            "total_users": total_users,
            "total_admins": total_admins,
            "total_destinations": total_destinations,
            "total_categories": total_categories,
            "total_reviews": total_reviews,
            "recent_users": recent_users
        }