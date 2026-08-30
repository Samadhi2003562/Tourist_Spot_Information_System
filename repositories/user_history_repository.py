from bson.objectid import ObjectId

from utils.db import MongoDBConnection


class UserHistoryRepository:
    """
    Repository Pattern:
    Handles MongoDB operations for user history.
    """

    @staticmethod
    def get_collection():
        database = MongoDBConnection.get_database()

        if database is None:
            raise ConnectionError("MongoDB database connection is not available.")

        return database["user_history"]

    @staticmethod
    def add_history(history_document):
        collection = UserHistoryRepository.get_collection()
        return collection.insert_one(history_document)

    @staticmethod
    def get_user_history(user_id):
        collection = UserHistoryRepository.get_collection()

        return list(
            collection.find({
                "user_id": ObjectId(user_id)
            }).sort("created_at", -1)
        )

    @staticmethod
    def get_history_by_id(history_id):
        collection = UserHistoryRepository.get_collection()

        return collection.find_one({
            "_id": ObjectId(history_id)
        })

    @staticmethod
    def delete_history_item(user_id, history_id):
        collection = UserHistoryRepository.get_collection()

        return collection.delete_one({
            "_id": ObjectId(history_id),
            "user_id": ObjectId(user_id)
        })

    @staticmethod
    def delete_all_user_history(user_id):
        collection = UserHistoryRepository.get_collection()

        return collection.delete_many({
            "user_id": ObjectId(user_id)
        })

    @staticmethod
    def create_indexes():
        collection = UserHistoryRepository.get_collection()

        collection.create_index("user_id")
        collection.create_index("history_type")
        collection.create_index("created_at")