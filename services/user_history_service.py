from datetime import datetime
from bson.objectid import ObjectId

from repositories.user_history_repository import UserHistoryRepository


class UserHistoryService:
    """
    Service Layer:
    Handles user search/view history.
    """

    @staticmethod
    def add_search_history(user_id, query, language_name, results_count, top_result=None):
        if not user_id:
            return

        top_result = top_result or {}

        history_document = {
            "user_id": ObjectId(user_id),
            "history_type": "search",
            "title": f"Search: {query}",
            "query": query,
            "language": language_name,
            "results_count": results_count,
            "destination_id": top_result.get("mongo_id", ""),
            "destination_name": top_result.get("destination_name", ""),
            "district": top_result.get("district", ""),
            "category": top_result.get("category", ""),
            "created_at": datetime.utcnow()
        }

        UserHistoryRepository.add_history(history_document)
        UserHistoryRepository.create_indexes()

    @staticmethod
    def add_destination_view_history(user_id, destination):
        if not user_id or not destination:
            return

        history_document = {
            "user_id": ObjectId(user_id),
            "history_type": "destination_view",
            "title": f"Viewed: {destination.get('destination_name', '')}",
            "query": "",
            "language": "",
            "results_count": 0,
            "destination_id": str(destination.get("_id")),
            "destination_name": destination.get("destination_name", ""),
            "district": destination.get("district", ""),
            "category": destination.get("category", ""),
            "created_at": datetime.utcnow()
        }

        UserHistoryRepository.add_history(history_document)
        UserHistoryRepository.create_indexes()

    @staticmethod
    def get_user_history(user_id):
        if not user_id:
            return []

        return UserHistoryRepository.get_user_history(user_id)

    @staticmethod
    def delete_history_item(user_id, history_id):
        if not user_id or not history_id:
            return {
                "success": False,
                "message": "History item not found."
            }

        UserHistoryRepository.delete_history_item(user_id, history_id)

        return {
            "success": True,
            "message": "History item deleted successfully."
        }

    @staticmethod
    def clear_user_history(user_id):
        if not user_id:
            return {
                "success": False,
                "message": "Please login first."
            }

        UserHistoryRepository.delete_all_user_history(user_id)

        return {
            "success": True,
            "message": "All history deleted successfully."
        }