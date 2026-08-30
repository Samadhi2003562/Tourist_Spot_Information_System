import os
import sys
from dotenv import load_dotenv

# Allow script to import project files
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from factories.app_factory import create_app
from services.csv_import_service import CSVImportService


def seed_destinations():
    load_dotenv()

    app = create_app()

    with app.app_context():
        csv_path = os.path.abspath(
            os.path.join(
                os.path.dirname(__file__),
                "..",
                "data",
                "destinations.csv"
            )
        )

        print("Starting CSV import...")
        print(f"CSV path: {csv_path}")

        result = CSVImportService.import_destinations_from_csv(csv_path)

        print(result["message"])
        print(f"Total inserted: {result['inserted_count']}")


if __name__ == "__main__":
    seed_destinations()