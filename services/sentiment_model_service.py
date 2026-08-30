import os
import re
import json
from collections import Counter

import joblib


class SentimentModelService:
    """
    Loads the trained sentiment model from:
    ai_model/sentiment/tourism_sentiment_model.joblib

    Supports:
    - Single review prediction
    - Multiple review analysis
    - Dashboard summary
    """

    _model = None
    _metadata = None

    @staticmethod
    def get_project_root():
        return os.path.abspath(
            os.path.join(
                os.path.dirname(__file__),
                ".."
            )
        )

    @staticmethod
    def get_sentiment_folder():
        """
        Your screenshot shows ai_model/sentiment.
        If your folder name is ai_models, this also supports it.
        """

        project_root = SentimentModelService.get_project_root()

        possible_folders = [
            os.path.join(project_root, "ai_model", "sentiment"),
            os.path.join(project_root, "ai_models", "sentiment")
        ]

        for folder in possible_folders:
            if os.path.exists(folder):
                return folder

        # Default path based on your screenshot
        return os.path.join(project_root, "ai_model", "sentiment")

    @staticmethod
    def get_model_path():
        return os.path.join(
            SentimentModelService.get_sentiment_folder(),
            "tourism_sentiment_model.joblib"
        )

    @staticmethod
    def get_metadata_path():
        return os.path.join(
            SentimentModelService.get_sentiment_folder(),
            "metadata.json"
        )

    @staticmethod
    def get_classification_report_path():
        return os.path.join(
            SentimentModelService.get_sentiment_folder(),
            "classification_report.json"
        )

    @staticmethod
    def load_model():
        if SentimentModelService._model is None:
            model_path = SentimentModelService.get_model_path()

            if not os.path.exists(model_path):
                raise FileNotFoundError(
                    f"Sentiment model not found at: {model_path}"
                )

            SentimentModelService._model = joblib.load(model_path)

        return SentimentModelService._model

    @staticmethod
    def load_metadata():
        if SentimentModelService._metadata is None:
            metadata_path = SentimentModelService.get_metadata_path()

            if os.path.exists(metadata_path):
                with open(metadata_path, "r", encoding="utf-8") as file:
                    SentimentModelService._metadata = json.load(file)
            else:
                SentimentModelService._metadata = {}

        return SentimentModelService._metadata

    @staticmethod
    def clean_text(text):
        if text is None:
            return ""

        text = str(text)
        text = re.sub(r"[\x00-\x1f\x7f-\x9f]", " ", text)
        text = re.sub(r"\s+", " ", text)

        return text.strip()

    @staticmethod
    def split_reviews(review_text):
        """
        Splits user input into separate reviews.
        Best method: one review per line.
        """

        if not review_text:
            return []

        lines = str(review_text).splitlines()

        reviews = []

        for line in lines:
            cleaned_line = SentimentModelService.clean_text(line)

            if cleaned_line:
                reviews.append(cleaned_line)

        if not reviews:
            cleaned_text = SentimentModelService.clean_text(review_text)

            if cleaned_text:
                reviews.append(cleaned_text)

        return reviews

    @staticmethod
    def predict_sentiment(review_text):
        """
        Predicts sentiment for one review.
        """

        review_text = SentimentModelService.clean_text(review_text)

        if not review_text:
            return {
                "success": False,
                "message": "Review text is required."
            }

        model = SentimentModelService.load_model()

        prediction = model.predict([review_text])[0]

        probabilities = model.predict_proba([review_text])[0]
        classes = model.classes_

        probability_map = {
            label: round(float(probability) * 100, 2)
            for label, probability in zip(classes, probabilities)
        }

        confidence = probability_map.get(prediction, 0)

        return {
            "success": True,
            "review_text": review_text,
            "sentiment": prediction,
            "confidence": confidence,
            "probabilities": probability_map
        }

    @staticmethod
    def extract_keywords(text, top_n=10):
        text = str(text).lower()

        text = re.sub(r"[^a-zA-Z\s]", " ", text)

        words = text.split()

        stop_words = {
            "the", "is", "are", "was", "were", "and", "or", "but", "with",
            "this", "that", "very", "for", "from", "have", "has", "had",
            "you", "your", "they", "their", "our", "his", "her", "its",
            "can", "could", "would", "should", "there", "here", "about",
            "into", "than", "then", "also", "been", "being", "will",
            "place", "places", "trip", "tour", "tourist", "destination"
        }

        useful_words = [
            word for word in words
            if len(word) > 2 and word not in stop_words
        ]

        counter = Counter(useful_words)

        return [
            {
                "word": word,
                "count": count
            }
            for word, count in counter.most_common(top_n)
        ]

    @staticmethod
    def analyze_reviews(review_text):
        """
        Analyzes multiple tourist reviews and returns dashboard-friendly result.
        """

        reviews = SentimentModelService.split_reviews(review_text)

        if not reviews:
            return {
                "success": False,
                "message": "Please enter at least one review."
            }

        individual_results = []

        sentiment_counts = {
            "positive": 0,
            "neutral": 0,
            "negative": 0
        }

        total_confidence = 0

        for review in reviews:
            result = SentimentModelService.predict_sentiment(review)

            if not result["success"]:
                continue

            sentiment = result["sentiment"]

            sentiment_counts[sentiment] = sentiment_counts.get(sentiment, 0) + 1

            total_confidence += result["confidence"]

            individual_results.append(result)

        total_reviews = len(individual_results)

        if total_reviews == 0:
            return {
                "success": False,
                "message": "No valid reviews found."
            }

        sentiment_percentages = {
            sentiment: round((count / total_reviews) * 100, 2)
            for sentiment, count in sentiment_counts.items()
        }

        final_sentiment = max(
            sentiment_counts,
            key=sentiment_counts.get
        )

        average_confidence = round(total_confidence / total_reviews, 2)

        keywords = SentimentModelService.extract_keywords(
            " ".join(reviews),
            top_n=10
        )

        metadata = SentimentModelService.load_metadata()

        return {
            "success": True,
            "message": "Reviews analyzed successfully.",
            "total_reviews": total_reviews,
            "final_sentiment": final_sentiment,
            "average_confidence": average_confidence,
            "sentiment_counts": sentiment_counts,
            "sentiment_percentages": sentiment_percentages,
            "keywords": keywords,
            "individual_results": individual_results,
            "model_metadata": metadata
        }