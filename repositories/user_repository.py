from bson.objectid import ObjectId

from utils.db import MongoDBConnection


class UserRepository:
    """
    Repository Pattern:
    Handles all MongoDB operations for users.
    """

    @staticmethod
    def get_collection():
        database = MongoDBConnection.get_database()

        if database is None:
            raise ConnectionError("MongoDB database connection is not available.")

        return database["users"]

    @staticmethod
    def get_all_users():
        collection = UserRepository.get_collection()

        return list(
            collection.find({}).sort("created_at", -1)
        )

    @staticmethod
    def get_user_by_id(user_id):
        collection = UserRepository.get_collection()

        return collection.find_one({
            "_id": ObjectId(user_id)
        })

    @staticmethod
    def get_user_by_email(email):
        collection = UserRepository.get_collection()

        return collection.find_one({
            "email": {
                "$regex": f"^{email}$",
                "$options": "i"
            }
        })

    @staticmethod
    def insert_user(user_document):
        collection = UserRepository.get_collection()
        return collection.insert_one(user_document)

    @staticmethod
    def update_user(user_id, updated_document):
        collection = UserRepository.get_collection()

        return collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": updated_document}
        )

    @staticmethod
    def delete_user(user_id):
        collection = UserRepository.get_collection()

        return collection.delete_one({
            "_id": ObjectId(user_id)
        })

    @staticmethod
    def count_users():
        collection = UserRepository.get_collection()
        return collection.count_documents({})

    @staticmethod
    def count_admins():
        collection = UserRepository.get_collection()
        return collection.count_documents({"role": "admin"})