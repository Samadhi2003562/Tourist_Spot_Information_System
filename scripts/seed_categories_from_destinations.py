import os
import sys
from datetime import datetime
from dotenv import load_dotenv

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from factories.app_factory import create_app
from utils.db import MongoDBConnection


def seed_categories_from_destinations():
    load_dotenv()

    app = create_app()

    with app.app_context():
        database = MongoDBConnection.get_database()

        destinations_collection = database["destinations"]
        categories_collection = database["categories"]

        category_names = destinations_collection.distinct("category")

        inserted_count = 0

        for category_name in category_names:
            if not category_name:
                continue

            existing_category = categories_collection.find_one({
                "category_name": {
                    "$regex": f"^{category_name}$",
                    "$options": "i"
                }
            })

            if existing_category:
                continue

            categories_collection.insert_one({
                "category_name": category_name,
                "description": f"{category_name} tourist destinations in Sri Lanka.",
                "icon": "🏷️",
                "status": "active",
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            })

            inserted_count += 1

        categories_collection.create_index("category_name", unique=True)
        categories_collection.create_index("status")

        print("Categories seeded successfully.")
        print(f"Total inserted: {inserted_count}")


if __name__ == "__main__":
    seed_categories_from_destinations()