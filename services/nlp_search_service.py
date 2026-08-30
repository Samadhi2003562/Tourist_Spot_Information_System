import numpy as np

from services.embedding_service import EmbeddingService
from repositories.destination_repository import DestinationRepository
from utils.language_utils import LanguageUtils


class NLPSearchService:
    """
    NLP Semantic Search Service:
    1. Converts user query into embedding vector
    2. Gets destination embeddings from MongoDB
    3. Calculates cosine similarity
    4. Returns the most meaningful matching places
    5. Translates answer to user language
    """

    @staticmethod
    def cosine_similarity(vector_a, vector_b):
        vector_a = np.array(vector_a)
        vector_b = np.array(vector_b)

        dot_product = np.dot(vector_a, vector_b)
        norm_a = np.linalg.norm(vector_a)
        norm_b = np.linalg.norm(vector_b)

        if norm_a == 0 or norm_b == 0:
            return 0.0

        return float(dot_product / (norm_a * norm_b))

    @staticmethod
    def search_destinations(user_query, top_k=10):
        if not user_query or not user_query.strip():
            return {
                "success": False,
                "message": "Please enter a search query.",
                "language": "en",
                "language_name": "English",
                "results": []
            }

        query_language = LanguageUtils.detect_language(user_query)

        query_embedding = EmbeddingService.encode_text(user_query)

        destinations = DestinationRepository.get_all_destinations()

        if not destinations:
            return {
                "success": False,
                "message": "No destinations found in MongoDB. Please import the CSV data first.",
                "language": query_language,
                "language_name": LanguageUtils.get_language_name(query_language),
                "results": []
            }

        results = []

        for destination in destinations:
            destination_embedding = destination.get("embedding")

            if not destination_embedding:
                continue

            similarity = NLPSearchService.cosine_similarity(
                query_embedding,
                destination_embedding
            )

            results.append({
                "mongo_id": str(destination.get("_id")),
                "destination_id": destination.get("destination_id", ""),
                "destination_name": destination.get("destination_name", ""),
                "district": destination.get("district", ""),
                "location": destination.get("location", ""),
                "in_time": destination.get("in_time", ""),
                "out_time": destination.get("out_time", ""),
                "best_visiting_time": destination.get("best_visiting_time", ""),
                "entry_fee_local": destination.get("entry_fee_local", ""),
                "entry_fee_foreign": destination.get("entry_fee_foreign", ""),
                "category": destination.get("category", ""),
                "activities": destination.get("activities", ""),
                "image_url": destination.get("image_url", ""),
                "map_url": destination.get("map_url", ""),
                "image_alt_text": destination.get("image_alt_text", ""),
                "description": destination.get("description", ""),
                "practical_tips": destination.get("practical_tips", ""),
                "similarity_score": round(similarity * 100, 2)
            })

        results = sorted(
            results,
            key=lambda item: item["similarity_score"],
            reverse=True
        )

        top_results = results[:top_k]

        english_answer = NLPSearchService.generate_english_answer(
            user_query,
            top_results
        )

        translated_answer = LanguageUtils.translate_text(
            english_answer,
            query_language
        )

        return {
            "success": True,
            "message": translated_answer,
            "language": query_language,
            "language_name": LanguageUtils.get_language_name(query_language),
            "results": top_results
        }

    @staticmethod
    def generate_english_answer(user_query, results):
        if not results:
            return "I could not find a matching tourist destination for your search."

        best_place = results[0]

        answer = (
            f"Based on your search, the best matching tourist destination is "
            f"{best_place['destination_name']} in {best_place['district']}. "
            f"It matches your query with a similarity score of "
            f"{best_place['similarity_score']}%. "
            f"This destination belongs to the category: {best_place['category']}. "
            f"Recommended activities include: {best_place['activities']}. "
            f"The best visiting time is {best_place['best_visiting_time']}."
        )

        return answer