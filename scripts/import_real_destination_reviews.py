import os
import sys
import csv
import difflib
from pathlib import Path
from datetime import datetime

from dotenv import load_dotenv
from pymongo import MongoClient


# ---------------------------------------------------------
# Project path setup
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(PROJECT_ROOT))

load_dotenv(PROJECT_ROOT / ".env")

from services.sentiment_model_service import SentimentModelService


CSV_FILE_PATH = PROJECT_ROOT / "data" / "real_destination_reviews.csv"


def get_database():
    mongo_uri = (
        os.getenv("MONGO_URI")
        or os.getenv("MONGODB_URI")
        or os.getenv("DATABASE_URI")
    )

    database_name = (
        os.getenv("MONGO_DB_NAME")
        or os.getenv("DATABASE_NAME")
        or os.getenv("DB_NAME")
        or os.getenv("MONGO_DATABASE")
        or os.getenv("MONGODB_DATABASE")
    )

    if not mongo_uri:
        raise ValueError("MongoDB URI not found in .env file.")

    if not database_name:
        raise ValueError("MongoDB database name not found in .env file.")

    client = MongoClient(mongo_uri)

    return client[database_name]


def clean_value(value):
    if value is None:
        return ""

    return str(value).strip()


def normalize_text(value):
    value = clean_value(value).lower()

    value = value.replace("'", "")
    value = value.replace('"', "")
    value = value.replace("(", "")
    value = value.replace(")", "")
    value = value.replace("-", " ")
    value = value.replace("_", " ")

    while "  " in value:
        value = value.replace("  ", " ")

    return value.strip()


def get_destinations(db):
    return list(db["destinations"].find({}))


def find_destination(row_destination_name, destinations):
    """
    Finds destination using:
    1. Exact normalized match
    2. Partial match
    3. Fuzzy match
    """

    search_name = normalize_text(row_destination_name)

    if not search_name:
        return None, []

    destination_name_map = {}

    for destination in destinations:
        db_name = destination.get("destination_name", "")
        normalized_db_name = normalize_text(db_name)

        if normalized_db_name:
            destination_name_map[normalized_db_name] = destination

    # 1. Exact match
    if search_name in destination_name_map:
        return destination_name_map[search_name], []

    # 2. Partial match
    partial_matches = []

    for normalized_db_name, destination in destination_name_map.items():
        if search_name in normalized_db_name or normalized_db_name in search_name:
            partial_matches.append(destination)

    if len(partial_matches) == 1:
        return partial_matches[0], []

    if len(partial_matches) > 1:
        suggestions = [
            destination.get("destination_name", "")
            for destination in partial_matches[:5]
        ]

        return None, suggestions

    # 3. Fuzzy match
    all_names = list(destination_name_map.keys())

    close_matches = difflib.get_close_matches(
        search_name,
        all_names,
        n=5,
        cutoff=0.55
    )

    if len(close_matches) == 1:
        return destination_name_map[close_matches[0]], []

    suggestions = [
        destination_name_map[name].get("destination_name", "")
        for name in close_matches
    ]

    return None, suggestions


def get_users_map(db):
    users = list(db["users"].find({}))

    user_email_map = {}
    user_list = []

    for user in users:
        email = normalize_text(user.get("email"))

        if email:
            user_email_map[email] = user

        user_list.append(user)

    return user_email_map, user_list


def get_user_for_review(row, user_email_map, user_list, index):
    csv_user_email = normalize_text(row.get("user_email"))

    if csv_user_email and csv_user_email in user_email_map:
        return user_email_map[csv_user_email]

    if user_list:
        return user_list[index % len(user_list)]

    return None


def create_review_document(destination, user, row):
    review_text = clean_value(row.get("review_text"))
    review_source = clean_value(row.get("review_source")) or "Real review import"

    sentiment_result = SentimentModelService.predict_sentiment(review_text)

    sentiment = sentiment_result.get("sentiment", "neutral")
    confidence = sentiment_result.get("confidence", 0)
    probabilities = sentiment_result.get("probabilities", {})

    return {
        "user_id": user["_id"],
        "destination_id": destination["_id"],

        "destination_name": destination.get("destination_name", ""),
        "user_name": user.get("full_name", "User"),
        "user_email": user.get("email", ""),

        "review_text": review_text,

        "sentiment": sentiment,
        "confidence": confidence,
        "probabilities": {
            "positive": round(float(probabilities.get("positive", 0)), 2),
            "neutral": round(float(probabilities.get("neutral", 0)), 2),
            "negative": round(float(probabilities.get("negative", 0)), 2)
        },

        "review_source": review_source,
        "is_demo_review": False,
        "is_real_import": True,

        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }


def create_indexes(db):
    collection = db["user_reviews"]

    collection.create_index("destination_id")
    collection.create_index("user_id")
    collection.create_index("sentiment")
    collection.create_index("created_at")
    collection.create_index("is_real_import")


def import_real_reviews():
    db = get_database()

    if not CSV_FILE_PATH.exists():
        print(f"CSV file not found: {CSV_FILE_PATH}")
        return

    destinations = get_destinations(db)
    user_email_map, user_list = get_users_map(db)

    if not destinations:
        print("No destinations found in MongoDB.")
        return

    if not user_list:
        print("No users found in MongoDB. Please create users first.")
        return

    create_indexes(db)

    review_documents = []
    skipped_rows = []

    with open(CSV_FILE_PATH, "r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)

        for index, row in enumerate(reader):
            destination_name = clean_value(row.get("destination_name"))
            review_text = clean_value(row.get("review_text"))

            if not destination_name or not review_text:
                skipped_rows.append({
                    "row": index + 2,
                    "reason": "Missing destination_name or review_text"
                })
                continue

            destination, suggestions = find_destination(
                row_destination_name=destination_name,
                destinations=destinations
            )

            if not destination:
                suggestion_text = ""

                if suggestions:
                    suggestion_text = " | Possible matches: " + ", ".join(suggestions)

                skipped_rows.append({
                    "row": index + 2,
                    "reason": f"Destination not found: {destination_name}{suggestion_text}"
                })
                continue

            user = get_user_for_review(
                row=row,
                user_email_map=user_email_map,
                user_list=user_list,
                index=index
            )

            if not user:
                skipped_rows.append({
                    "row": index + 2,
                    "reason": "No user available"
                })
                continue

            try:
                review_document = create_review_document(
                    destination=destination,
                    user=user,
                    row=row
                )

                review_documents.append(review_document)

                print(
                    f"Prepared review for: "
                    f"{destination_name} -> {destination.get('destination_name')}"
                )

            except Exception as error:
                skipped_rows.append({
                    "row": index + 2,
                    "reason": str(error)
                })

    if review_documents:
        result = db["user_reviews"].insert_many(review_documents)

        print("---------------------------------------------")
        print("Real review import completed.")
        print(f"Reviews inserted: {len(result.inserted_ids)}")
        print(f"Rows skipped: {len(skipped_rows)}")
        print("---------------------------------------------")

    else:
        print("No reviews inserted.")

    if skipped_rows:
        print("\nSkipped rows:")
        for skipped in skipped_rows:
            print(f"Row {skipped['row']}: {skipped['reason']}")


if __name__ == "__main__":
    import_real_reviews()