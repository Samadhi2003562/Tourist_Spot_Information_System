from pymongo import MongoClient


class MongoDBConnection:
    """
    Singleton Design Pattern:
    Only one MongoDB client connection is created and reused.
    """

    _client = None
    _database = None

    @classmethod
    def init_app(cls, app):
        mongo_uri = app.config.get("MONGO_URI")
        db_name = app.config.get("MONGO_DB_NAME")

        try:
            if cls._client is None:
                cls._client = MongoClient(mongo_uri, serverSelectionTimeoutMS=3000)
                cls._database = cls._client[db_name]

                # Test connection
                cls._client.server_info()

                print("MongoDB connected successfully")

        except Exception as error:
            print("MongoDB connection failed")
            print(error)
            print("Home page can still run. We will fix MongoDB setup in the next step.")

    @classmethod
    def get_database(cls):
        return cls._database