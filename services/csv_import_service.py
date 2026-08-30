import os
import pandas as pd

from services.embedding_service import EmbeddingService
from repositories.destination_repository import DestinationRepository


class CSVImportService:
    """
    Imports destination CSV data into MongoDB.
    Also creates NLP embedding vectors for semantic search.
    """

    @staticmethod
    def clean_value(value):
        if pd.isna(value):
            return ""

        return str(value).strip()

    @staticmethod
    def create_search_text(row):
        """
        Combines important columns into one searchable meaning text.
        This is what the NLP model converts into an embedding vector.
        """

        category_value = CSVImportService.clean_value(row.get("category"))

        if not category_value:
            category_value = CSVImportService.clean_value(row.get("category.1"))

        fields = [
            CSVImportService.clean_value(row.get("destination_name")),
            CSVImportService.clean_value(row.get("district")),
            CSVImportService.clean_value(row.get("location")),
            category_value,
            CSVImportService.clean_value(row.get("activities")),
            CSVImportService.clean_value(row.get("description")),
            CSVImportService.clean_value(row.get("practical_tips")),
            CSVImportService.clean_value(row.get("review_notes"))
        ]

        return " ".join([field for field in fields if field])

    @staticmethod
    def import_destinations_from_csv(csv_path):
        if not os.path.exists(csv_path):
            return {
                "success": False,
                "message": f"CSV file not found: {csv_path}",
                "inserted_count": 0
            }

        dataframe = pd.read_csv(csv_path)

        destination_documents = []

        for index, row in dataframe.iterrows():
            category_value = CSVImportService.clean_value(row.get("category"))

            if not category_value:
                category_value = CSVImportService.clean_value(row.get("category.1"))

            search_text = CSVImportService.create_search_text(row)

            embedding = EmbeddingService.encode_text(search_text)

            document = {
                "destination_id": CSVImportService.clean_value(row.get("destination_id")),
                "destination_name": CSVImportService.clean_value(row.get("destination_name")),
                "district": CSVImportService.clean_value(row.get("district")),
                "location": CSVImportService.clean_value(row.get("location")),
                "in_time": CSVImportService.clean_value(row.get("in_time")),
                "out_time": CSVImportService.clean_value(row.get("out_time")),
                "best_visiting_time": CSVImportService.clean_value(row.get("best_visiting_time")),
                "entry_fee_local": CSVImportService.clean_value(row.get("entry_fee_local")),
                "entry_fee_foreign": CSVImportService.clean_value(row.get("entry_fee_foreign")),
                "category": category_value,
                "activities": CSVImportService.clean_value(row.get("activities")),
                "image_url": CSVImportService.clean_value(row.get("image_url")),
                "map_url": CSVImportService.clean_value(row.get("map_url")),
                "image_alt_text": CSVImportService.clean_value(row.get("image_alt_text")),
                "description": CSVImportService.clean_value(row.get("description")),
                "practical_tips": CSVImportService.clean_value(row.get("practical_tips")),
                "review_notes": CSVImportService.clean_value(row.get("review_notes")),
                "search_text": search_text,
                "embedding": embedding
            }

            destination_documents.append(document)

            print(
                f"Prepared {index + 1}/{len(dataframe)}: "
                f"{document['destination_name']}"
            )

        DestinationRepository.delete_all_destinations()
        DestinationRepository.insert_many_destinations(destination_documents)
        DestinationRepository.create_indexes()

        return {
            "success": True,
            "message": "CSV data imported successfully into MongoDB.",
            "inserted_count": len(destination_documents)
        }