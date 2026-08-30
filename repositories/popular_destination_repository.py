from utils.db import MongoDBConnection


class PopularDestinationRepository:
    """
    Repository Pattern:
    Reads destinations, favorites, and user history data to calculate popular destinations.
    """

    @staticmethod
    def get_database():
        database = MongoDBConnection.get_database()

        if database is None:
            raise ConnectionError("MongoDB database connection is not available.")

        return database

    @staticmethod
    def get_all_destinations():
        database = PopularDestinationRepository.get_database()

        return list(database["destinations"].find({}))

    @staticmethod
    def get_favorite_counts():
        """
        Counts how many times each destination was added to favorites.
        favorites.destination_id is stored as ObjectId.
        """

        database = PopularDestinationRepository.get_database()

        pipeline = [
            {
                "$group": {
                    "_id": "$destination_id",
                    "favorite_count": {
                        "$sum": 1
                    }
                }
            }
        ]

        return list(database["favorites"].aggregate(pipeline))

    @staticmethod
    def get_history_counts():
        """
        Counts how many times each destination appears in user history.

        user_history.destination_id is stored as string.
        history_type can be:
        - search
        - destination_view
        """

        database = PopularDestinationRepository.get_database()

        pipeline = [
            {
                "$match": {
                    "destination_id": {
                        "$exists": True,
                        "$ne": ""
                    }
                }
            },
            {
                "$group": {
                    "_id": {
                        "destination_id": "$destination_id",
                        "history_type": "$history_type"
                    },
                    "count": {
                        "$sum": 1
                    }
                }
            }
        ]

        return list(database["user_history"].aggregate(pipeline))