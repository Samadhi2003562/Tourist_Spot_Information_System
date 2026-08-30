from repositories.destination_repository import DestinationRepository


class DestinationDetailService:
    """
    Service Layer:
    Handles destination detail page logic.
    """

    @staticmethod
    def get_destination_detail(destination_id):
        destination = DestinationRepository.get_destination_by_id(destination_id)

        if not destination:
            return None

        return destination