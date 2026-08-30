from datetime import datetime
from bson.objectid import ObjectId

from repositories.favorite_repository import FavoriteRepository
from repositories.destination_repository import DestinationRepository


class FavoriteService:
    """
    Service Layer:
    Handles add, remove, and display favorite destinations.
    """

    @staticmethod
    def add_favorite(user_id, destination_id):
        if not user_id:
            return {
                "success": False,
                "requires_login": True,
                "message": "Please login before adding favorites."
            }

        if not destination_id:
            return {
                "success": False,
                "message": "Destination ID is required."
            }

        destination = DestinationRepository.get_destination_by_id(destination_id)

        if not destination:
            return {
                "success": False,
                "message": "Destination not found."
            }

        existing_favorite = FavoriteRepository.find_favorite(
            user_id,
            destination_id
        )

        if existing_favorite:
            return {
                "success": True,
                "already_added": True,
                "message": "This destination is already in your favorites."
            }

        favorite_document = {
            "user_id": ObjectId(user_id),
            "destination_id": ObjectId(destination_id),
            "destination_name": destination.get("destination_name", ""),
            "added_at": datetime.utcnow()
        }

        FavoriteRepository.add_favorite(favorite_document)
        FavoriteRepository.create_indexes()

        return {
            "success": True,
            "already_added": False,
            "message": "Destination added to favorites."
        }

    @staticmethod
    def remove_favorite(user_id, destination_id):
        if not user_id:
            return {
                "success": False,
                "requires_login": True,
                "message": "Please login first."
            }

        if not destination_id:
            return {
                "success": False,
                "message": "Destination ID is required."
            }

        FavoriteRepository.delete_favorite(
            user_id,
            destination_id
        )

        return {
            "success": True,
            "message": "Destination removed from favorites."
        }

    @staticmethod
    def get_user_favorites(user_id):
        if not user_id:
            return []

        return FavoriteRepository.get_user_favorites(user_id)