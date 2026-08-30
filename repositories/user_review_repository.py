from bson.objectid import ObjectId

from utils.db import MongoDBConnection


class UserReviewRepository:
    """
    Repository Pattern:
    Handles MongoDB operations for user destination reviews.
    """

    @staticmethod
    def get_collection():
        database = MongoDBConnection.get_database()

        if database is None:
            raise ConnectionError("MongoDB database connection is not available.")

        return database["user_reviews"]

    @staticmethod
    def insert_review(review_document):
        collection = UserReviewRepository.get_collection()
        return collection.insert_one(review_document)

    @staticmethod
    def get_review_by_id(review_id):
        collection = UserReviewRepository.get_collection()

        return collection.find_one({
            "_id": ObjectId(review_id)
        })

    @staticmethod
    def get_reviews_by_destination(destination_id):
        collection = UserReviewRepository.get_collection()

        pipeline = [
            {
                "$match": {
                    "destination_id": ObjectId(destination_id)
                }
            },
            {
                "$lookup": {
                    "from": "users",
                    "localField": "user_id",
                    "foreignField": "_id",
                    "as": "user"
                }
            },
            {
                "$unwind": {
                    "path": "$user",
                    "preserveNullAndEmptyArrays": True
                }
            },
            {
                "$sort": {
                    "created_at": -1
                }
            }
        ]

        return list(collection.aggregate(pipeline))

    @staticmethod
    def delete_review(review_id):
        collection = UserReviewRepository.get_collection()

        return collection.delete_one({
            "_id": ObjectId(review_id)
        })

    @staticmethod
    def delete_review_by_user(review_id, user_id):
        collection = UserReviewRepository.get_collection()

        return collection.delete_one({
            "_id": ObjectId(review_id),
            "user_id": ObjectId(user_id)
        })

    @staticmethod
    def create_indexes():
        collection = UserReviewRepository.get_collection()

        collection.create_index("destination_id")
        collection.create_index("user_id")
        collection.create_index("sentiment")
        collection.create_index("created_at")