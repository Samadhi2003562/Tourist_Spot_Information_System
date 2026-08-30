from bson.objectid import ObjectId
from pymongo.errors import OperationFailure

from utils.db import MongoDBConnection


class DestinationRepository:
    """
    Repository Pattern:
    Handles all MongoDB operations for tourist destinations.
    """

    @staticmethod
    def get_collection():
        database = MongoDBConnection.get_database()

        if database is None:
            raise ConnectionError("MongoDB database connection is not available.")

        return database["destinations"]

    @staticmethod
    def delete_all_destinations():
        collection = DestinationRepository.get_collection()
        return collection.delete_many({})

    @staticmethod
    def insert_many_destinations(destination_documents):
        collection = DestinationRepository.get_collection()

        if not destination_documents:
            return None

        return collection.insert_many(destination_documents)

    @staticmethod
    def insert_destination(destination_document):
        collection = DestinationRepository.get_collection()
        return collection.insert_one(destination_document)

    @staticmethod
    def get_all_destinations():
        collection = DestinationRepository.get_collection()

        return list(
            collection.find({}).sort("destination_name", 1)
        )

    @staticmethod
    def get_all_destinations_unsorted():
        collection = DestinationRepository.get_collection()
        return list(collection.find({}))

    @staticmethod
    def get_destination_by_id(destination_id):
        collection = DestinationRepository.get_collection()

        return collection.find_one({
            "_id": ObjectId(destination_id)
        })

    @staticmethod
    def update_destination(destination_id, updated_document):
        collection = DestinationRepository.get_collection()

        return collection.update_one(
            {"_id": ObjectId(destination_id)},
            {"$set": updated_document}
        )

    @staticmethod
    def delete_destination(destination_id):
        collection = DestinationRepository.get_collection()

        return collection.delete_one({
            "_id": ObjectId(destination_id)
        })

    @staticmethod
    def count_destinations():
        collection = DestinationRepository.get_collection()
        return collection.count_documents({})
    

    @staticmethod
    def get_destinations_by_category(category_name):
        collection = DestinationRepository.get_collection()

        return list(
            collection.find({
                "category": {
                    "$regex": category_name,
                    "$options": "i"
                }
            }).sort("destination_name", 1)
        )

    @staticmethod
    def count_destinations_by_category(category_name):
        collection = DestinationRepository.get_collection()

        return collection.count_documents({
            "category": {
                "$regex": category_name,
                "$options": "i"
            }
        })

    @staticmethod
    def create_indexes():
        """
        Creates MongoDB indexes safely.

        Important:
        If an old destination_id_1 index already exists with different options,
        it will be dropped and recreated correctly.
        """

        collection = DestinationRepository.get_collection()

        try:
            existing_indexes = collection.index_information()

            # Drop old conflicting destination_id index if it exists
            if "destination_id_1" in existing_indexes:
                collection.drop_index("destination_id_1")
                print("Old destination_id_1 index dropped.")

            # Create new unique index for destination_id
            collection.create_index(
                "destination_id",
                unique=True,
                sparse=True,
                name="destination_id_1"
            )

            collection.create_index("destination_name")
            collection.create_index("district")
            collection.create_index("location")
            collection.create_index("category")

            print("Destination indexes created successfully.")

        except OperationFailure as error:
            print("Index creation warning:")
            print(error)

