from datetime import datetime
import re

from repositories.destination_repository import DestinationRepository
from services.embedding_service import EmbeddingService


class DestinationAdminService:
    """
    Service Layer:
    Handles admin destination add, edit, delete, list logic,
    automatic destination ID generation, NLP embedding creation,
    and multiple destination image links.
    """

    @staticmethod
    def clean_value(value):
        if value is None:
            return ""

        return str(value).strip()

    @staticmethod
    def generate_next_destination_id():
        """
        Automatically generates the next destination ID.

        Example:
        Existing: DEST001, DEST002, DEST081
        New ID:   DEST082
        """

        destinations = DestinationRepository.get_all_destinations_unsorted()

        highest_number = 0

        for destination in destinations:
            destination_id = destination.get("destination_id", "")

            if not destination_id:
                continue

            number_match = re.search(r"(\d+)", str(destination_id))

            if number_match:
                current_number = int(number_match.group(1))

                if current_number > highest_number:
                    highest_number = current_number

        next_number = highest_number + 1

        return f"DEST{next_number:03d}"

    @staticmethod
    def get_image_urls(form_data):
        """
        Gets up to 4 image URLs from the admin form.

        New fields:
        image_url_1
        image_url_2
        image_url_3
        image_url_4

        Also supports old field:
        image_url

        MongoDB will store:
        image_url  -> first image only
        image_urls -> all image links
        """

        image_urls = []

        for index in range(1, 5):
            image_url = DestinationAdminService.clean_value(
                form_data.get(f"image_url_{index}")
            )

            if image_url:
                image_urls.append(image_url)

        old_image_url = DestinationAdminService.clean_value(
            form_data.get("image_url")
        )

        if old_image_url and old_image_url not in image_urls:
            image_urls.insert(0, old_image_url)

        cleaned_image_urls = []

        for image_url in image_urls:
            if image_url and image_url not in cleaned_image_urls:
                cleaned_image_urls.append(image_url)

        return cleaned_image_urls

    @staticmethod
    def create_search_text(destination_data):
        """
        Creates meaningful text for NLP semantic search.
        This text is converted into an embedding vector.
        """

        fields = [
            destination_data.get("destination_name", ""),
            destination_data.get("district", ""),
            destination_data.get("location", ""),
            destination_data.get("category", ""),
            destination_data.get("activities", ""),
            destination_data.get("description", ""),
            destination_data.get("practical_tips", ""),
            destination_data.get("review_notes", "")
        ]

        return " ".join(
            [
                str(field).strip()
                for field in fields
                if str(field).strip()
            ]
        )

    @staticmethod
    def build_destination_document(form_data, destination_id=None):
        """
        Builds MongoDB document from admin form data.

        If destination_id is provided, it keeps that ID.
        If destination_id is not provided, it creates a new automatic ID.
        """

        if not destination_id:
            destination_id = DestinationAdminService.generate_next_destination_id()

        image_urls = DestinationAdminService.get_image_urls(form_data)
        main_image_url = image_urls[0] if image_urls else ""

        destination_data = {
            "destination_id": destination_id,

            "destination_name": DestinationAdminService.clean_value(
                form_data.get("destination_name")
            ),

            "district": DestinationAdminService.clean_value(
                form_data.get("district")
            ),

            "location": DestinationAdminService.clean_value(
                form_data.get("location")
            ),

            "in_time": DestinationAdminService.clean_value(
                form_data.get("in_time")
            ),

            "out_time": DestinationAdminService.clean_value(
                form_data.get("out_time")
            ),

            "best_visiting_time": DestinationAdminService.clean_value(
                form_data.get("best_visiting_time")
            ),

            "entry_fee_local": DestinationAdminService.clean_value(
                form_data.get("entry_fee_local")
            ),

            "entry_fee_foreign": DestinationAdminService.clean_value(
                form_data.get("entry_fee_foreign")
            ),

            "category": DestinationAdminService.clean_value(
                form_data.get("category")
            ),

            "activities": DestinationAdminService.clean_value(
                form_data.get("activities")
            ),

            # Main image for old pages/cards
            "image_url": main_image_url,

            # Multiple images for destination detail slider
            "image_urls": image_urls,

            "map_url": DestinationAdminService.clean_value(
                form_data.get("map_url")
            ),

            "image_alt_text": DestinationAdminService.clean_value(
                form_data.get("image_alt_text")
            ),

            "description": DestinationAdminService.clean_value(
                form_data.get("description")
            ),

            "practical_tips": DestinationAdminService.clean_value(
                form_data.get("practical_tips")
            ),

            "review_notes": DestinationAdminService.clean_value(
                form_data.get("review_notes")
            )
        }

        search_text = DestinationAdminService.create_search_text(destination_data)

        embedding = EmbeddingService.encode_text(search_text)

        destination_data["search_text"] = search_text
        destination_data["embedding"] = embedding
        destination_data["updated_at"] = datetime.utcnow()

        return destination_data

    @staticmethod
    def validate_destination(destination_data):
        if not destination_data.get("destination_name"):
            return {
                "success": False,
                "message": "Destination name is required."
            }

        if not destination_data.get("district"):
            return {
                "success": False,
                "message": "District is required."
            }

        if not destination_data.get("category"):
            return {
                "success": False,
                "message": "Category is required."
            }

        if not destination_data.get("description"):
            return {
                "success": False,
                "message": "Description is required."
            }

        return {
            "success": True,
            "message": "Validation successful."
        }

    @staticmethod
    def get_all_destinations():
        return DestinationRepository.get_all_destinations()

    @staticmethod
    def get_destination_by_id(destination_id):
        return DestinationRepository.get_destination_by_id(destination_id)

    @staticmethod
    def add_destination(form_data):
        """
        Adds a new destination.
        Destination ID is generated automatically.
        """

        auto_destination_id = DestinationAdminService.generate_next_destination_id()

        destination_document = DestinationAdminService.build_destination_document(
            form_data,
            destination_id=auto_destination_id
        )

        validation_result = DestinationAdminService.validate_destination(
            destination_document
        )

        if not validation_result["success"]:
            return validation_result

        destination_document["created_at"] = datetime.utcnow()

        DestinationRepository.insert_destination(destination_document)

        try:
            DestinationRepository.create_indexes()
        except Exception as error:
            print("Index creation skipped or failed:")
            print(error)

        return {
            "success": True,
            "message": f"Destination added successfully with ID {auto_destination_id}."
        }

    @staticmethod
    def update_destination(destination_id, form_data):
        """
        Updates an existing destination.
        Existing destination_id is preserved and cannot be changed from the form.
        """

        existing_destination = DestinationRepository.get_destination_by_id(
            destination_id
        )

        if not existing_destination:
            return {
                "success": False,
                "message": "Destination not found."
            }

        existing_destination_code = existing_destination.get("destination_id")

        if not existing_destination_code:
            existing_destination_code = DestinationAdminService.generate_next_destination_id()

        destination_document = DestinationAdminService.build_destination_document(
            form_data,
            destination_id=existing_destination_code
        )

        validation_result = DestinationAdminService.validate_destination(
            destination_document
        )

        if not validation_result["success"]:
            return validation_result

        DestinationRepository.update_destination(
            destination_id,
            destination_document
        )

        return {
            "success": True,
            "message": "Destination updated successfully."
        }

    @staticmethod
    def delete_destination(destination_id):
        DestinationRepository.delete_destination(destination_id)

        return {
            "success": True,
            "message": "Destination deleted successfully."
        }