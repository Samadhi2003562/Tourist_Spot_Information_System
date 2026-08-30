from bson.objectid import ObjectId

from utils.db import MongoDBConnection


class RecommendationRepository:
    """
    Repository Pattern:
    Reads user behavior data from MongoDB for recommendations.
    """

    @staticmethod
    def get_database():
        database = MongoDBConnection.get_database()

        if database is None:
            raise ConnectionError("MongoDB database connection is not available.")

        return database

    @staticmethod
    def get_all_destinations():
        database = RecommendationRepository.get_database()

        return list(database["destinations"].find({}))

    @staticmethod
    def get_user_history(user_id):
        database = RecommendationRepository.get_database()

        return list(
            database["user_history"].find({
                "user_id": ObjectId(user_id)
            }).sort("created_at", -1)
        )

    @staticmethod
    def get_user_favorites_with_destinations(user_id):
        database = RecommendationRepository.get_database()

        pipeline = [
            {
                "$match": {
                    "user_id": ObjectId(user_id)
                }
            },
            {
                "$lookup": {
                    "from": "destinations",
                    "localField": "destination_id",
                    "foreignField": "_id",
                    "as": "destination"
                }
            },
            {
                "$unwind": "$destination"
            }
        ]

        return list(database["favorites"].aggregate(pipeline))