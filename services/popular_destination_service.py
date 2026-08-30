from repositories.popular_destination_repository import PopularDestinationRepository


class PopularDestinationService:
    """
    Service Layer:
    Calculates top 10 popular destinations using user searches, views, and favorites.
    """

    @staticmethod
    def get_top_popular_destinations(limit=10):
        try:
            destinations = PopularDestinationRepository.get_all_destinations()
            favorite_counts = PopularDestinationRepository.get_favorite_counts()
            history_counts = PopularDestinationRepository.get_history_counts()

            favorite_count_map = {}
            search_count_map = {}
            view_count_map = {}

            # Favorite count map
            for item in favorite_counts:
                destination_id = str(item.get("_id"))
                favorite_count_map[destination_id] = item.get("favorite_count", 0)

            # History count maps
            for item in history_counts:
                group_id = item.get("_id", {})
                destination_id = str(group_id.get("destination_id", ""))
                history_type = group_id.get("history_type", "")
                count = item.get("count", 0)

                if history_type == "search":
                    search_count_map[destination_id] = count

                if history_type == "destination_view":
                    view_count_map[destination_id] = count

            popular_destinations = []

            for destination in destinations:
                mongo_id = str(destination.get("_id"))

                favorite_count = favorite_count_map.get(mongo_id, 0)
                search_count = search_count_map.get(mongo_id, 0)
                view_count = view_count_map.get(mongo_id, 0)

                popularity_score = (
                    favorite_count * 3
                    + view_count * 2
                    + search_count
                )

                if popularity_score <= 0:
                    continue

                destination["mongo_id"] = mongo_id
                destination["favorite_count"] = favorite_count
                destination["search_count"] = search_count
                destination["view_count"] = view_count
                destination["popularity_score"] = popularity_score

                popular_destinations.append(destination)

            popular_destinations = sorted(
                popular_destinations,
                key=lambda item: item["popularity_score"],
                reverse=True
            )

            return popular_destinations[:limit]

        except Exception as error:
            print("Popular destination calculation failed:")
            print(error)
            return []