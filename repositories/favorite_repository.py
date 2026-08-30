from bson.objectid import ObjectId

from utils.db import MongoDBConnection


class FavoriteRepository:
    """
    Repository Pattern:
    Handles MongoDB operations for user favorite destinations.
    """

    @staticmethod
    def get_collection():
        database = MongoDBConnection.get_database()

        if database is None:
            raise ConnectionError("MongoDB database connection is not available.")

        return database["favorites"]

    @staticmethod
    def find_favorite(user_id, destination_id):
        collection = FavoriteRepository.get_collection()

        return collection.find_one({
            "user_id": ObjectId(user_id),
            "destination_id": ObjectId(destination_id)
        })

    @staticmethod
    def add_favorite(favorite_document):
        collection = FavoriteRepository.get_collection()
        return collection.insert_one(favorite_document)

    @staticmethod
    def delete_favorite(user_id, destination_id):
        collection = FavoriteRepository.get_collection()

        return collection.delete_one({
            "user_id": ObjectId(user_id),
            "destination_id": ObjectId(destination_id)
        })

    @staticmethod
    def get_user_favorites(user_id):
        collection = FavoriteRepository.get_collection()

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
            },
            {
                "$sort": {
                    "added_at": -1
                }
            }
        ]

        return list(collection.aggregate(pipeline))

    @staticmethod
    def create_indexes():
        collection = FavoriteRepository.get_collection()

        existing_indexes = collection.index_information()

        if "user_id_1_destination_id_1" not in existing_indexes:
            collection.create_index(
                [("user_id", 1), ("destination_id", 1)],
                unique=True,
                name="user_id_1_destination_id_1"
            )

        collection.create_index("user_id")
        collection.create_index("destination_id")