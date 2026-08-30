from repositories.category_repository import CategoryRepository
from repositories.destination_repository import DestinationRepository


class PublicCategoryService:
    """
    Service Layer:
    Handles public category page and category destination listing.
    """

    @staticmethod
    def get_categories_with_destination_count():
        categories = CategoryRepository.get_all_categories()

        category_list = []

        for category in categories:
            # Only show active categories on the user side
            if category.get("status", "active") != "active":
                continue

            category_name = category.get("category_name", "")

            destination_count = DestinationRepository.count_destinations_by_category(
                category_name
            )

            category["destination_count"] = destination_count

            category_list.append(category)

        return category_list

    @staticmethod
    def get_category_and_destinations(category_id):
        category = CategoryRepository.get_category_by_id(category_id)

        if not category:
            return None, []

        category_name = category.get("category_name", "")

        destinations = DestinationRepository.get_destinations_by_category(
            category_name
        )

        return category, destinations