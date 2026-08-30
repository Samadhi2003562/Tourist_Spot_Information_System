import os
from sentence_transformers import SentenceTransformer


class EmbeddingService:
    """
    Singleton Pattern:
    Loads the multilingual NLP embedding model only once.
    LaBSE supports multilingual semantic meaning search.
    """

    _model = None

    @classmethod
    def get_model(cls):
        if cls._model is None:
            model_name = os.getenv(
                "EMBEDDING_MODEL_NAME",
                "sentence-transformers/LaBSE"
            )

            print("Loading multilingual NLP model. Please wait...")
            cls._model = SentenceTransformer(model_name)
            print("NLP model loaded successfully.")

        return cls._model

    @classmethod
    def encode_text(cls, text):
        """
        Converts text into embedding vector.
        normalize_embeddings=True makes cosine similarity easier and more stable.
        """

        if not text:
            text = ""

        model = cls.get_model()

        embedding = model.encode(
            text,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        return embedding.tolist()