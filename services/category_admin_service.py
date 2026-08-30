from datetime import datetime
from repositories.category_repository import CategoryRepository


class CategoryAdminService:
    """
    Service Layer:
    Handles admin category add, edit, delete and list logic.
    """

    @staticmethod
    def clean_value(value):
        if value is None:
            return ""

        return str(value).strip()

    @staticmethod
    def build_category_document(form_data):
        category_document = {
            "category_name": CategoryAdminService.clean_value(form_data.get("category_name")),
            "description": CategoryAdminService.clean_value(form_data.get("description")),
            "icon": CategoryAdminService.clean_value(form_data.get("icon")),
            "status": CategoryAdminService.clean_value(form_data.get("status")) or "active",
            "updated_at": datetime.utcnow()
        }

        return category_document

    @staticmethod
    def validate_category(category_document):
        if not category_document.get("category_name"):
            return {
                "success": False,
                "message": "Category name is required."
            }

        return {
            "success": True,
            "message": "Validation successful."
        }

    @staticmethod
    def get_all_categories():
        return CategoryRepository.get_all_categories()

    @staticmethod
    def get_active_categories():
        categories = CategoryRepository.get_all_categories()

        return [
            category for category in categories
            if category.get("status", "active") == "active"
        ]

    @staticmethod
    def get_category_by_id(category_id):
        return CategoryRepository.get_category_by_id(category_id)

    @staticmethod
    def add_category(form_data):
        category_document = CategoryAdminService.build_category_document(form_data)

        validation_result = CategoryAdminService.validate_category(category_document)

        if not validation_result["success"]:
            return validation_result

        existing_category = CategoryRepository.get_category_by_name(
            category_document["category_name"]
        )

        if existing_category:
            return {
                "success": False,
                "message": "This category already exists."
            }

        category_document["created_at"] = datetime.utcnow()

        CategoryRepository.insert_category(category_document)
        CategoryRepository.create_indexes()

        return {
            "success": True,
            "message": "Category added successfully."
        }

    @staticmethod
    def update_category(category_id, form_data):
        category_document = CategoryAdminService.build_category_document(form_data)

        validation_result = CategoryAdminService.validate_category(category_document)

        if not validation_result["success"]:
            return validation_result

        existing_category = CategoryRepository.get_category_by_name(
            category_document["category_name"]
        )

        if existing_category and str(existing_category["_id"]) != str(category_id):
            return {
                "success": False,
                "message": "Another category already uses this name."
            }

        CategoryRepository.update_category(category_id, category_document)

        return {
            "success": True,
            "message": "Category updated successfully."
        }

    @staticmethod
    def delete_category(category_id):
        CategoryRepository.delete_category(category_id)

        return {
            "success": True,
            "message": "Category deleted successfully."
        }