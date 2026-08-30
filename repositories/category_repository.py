from bson.objectid import ObjectId
from utils.db import MongoDBConnection


class CategoryRepository:
    """
    Repository Pattern:
    Handles all MongoDB operations for categories.
    """

    @staticmethod
    def get_collection():
        database = MongoDBConnection.get_database()

        if database is None:
            raise ConnectionError("MongoDB database connection is not available.")

        return database["categories"]

    @staticmethod
    def get_all_categories():
        collection = CategoryRepository.get_collection()
        return list(collection.find({}).sort("category_name", 1))

    @staticmethod
    def get_category_by_id(category_id):
        collection = CategoryRepository.get_collection()
        return collection.find_one({"_id": ObjectId(category_id)})

    @staticmethod
    def get_category_by_name(category_name):
        collection = CategoryRepository.get_collection()
        return collection.find_one({
            "category_name": {
                "$regex": f"^{category_name}$",
                "$options": "i"
            }
        })

    @staticmethod
    def insert_category(category_document):
        collection = CategoryRepository.get_collection()
        return collection.insert_one(category_document)

    @staticmethod
    def update_category(category_id, updated_document):
        collection = CategoryRepository.get_collection()
        return collection.update_one(
            {"_id": ObjectId(category_id)},
            {"$set": updated_document}
        )

    @staticmethod
    def delete_category(category_id):
        collection = CategoryRepository.get_collection()
        return collection.delete_one({"_id": ObjectId(category_id)})

    @staticmethod
    def count_categories():
        collection = CategoryRepository.get_collection()
        return collection.count_documents({})

    @staticmethod
    def create_indexes():
        collection = CategoryRepository.get_collection()
        collection.create_index("category_name", unique=True)
        collection.create_index("status")