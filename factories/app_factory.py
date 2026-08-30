import os
from flask import Flask, render_template, session
from dotenv import load_dotenv


from controllers.user_review_controller import user_review_bp
from controllers.review_analysis_controller import review_analysis_bp
from controllers.profile_controller import profile_bp
from controllers.ocr_controller import ocr_bp
from controllers.history_controller import history_bp
from controllers.category_controller import category_bp
from controllers.destination_controller import destination_bp
from controllers.favorite_controller import favorite_bp
from controllers.home_controller import home_bp
from controllers.auth_controller import auth_bp
from controllers.admin_controller import admin_bp
from controllers.search_controller import search_bp
from utils.db import MongoDBConnection
from repositories.user_repository import UserRepository



def create_app():
    load_dotenv()

    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

    app = Flask(
        __name__,
        template_folder=os.path.join(root_dir, "templates"),
        static_folder=os.path.join(root_dir, "static")
    )

    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "default_secret_key")
    app.config["MONGO_URI"] = os.getenv("MONGO_URI")
    app.config["MONGO_DB_NAME"] = os.getenv("MONGO_DB_NAME")

    MongoDBConnection.init_app(app)

    app.register_blueprint(home_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(search_bp)
    app.register_blueprint(favorite_bp)
    app.register_blueprint(destination_bp)
    app.register_blueprint(category_bp)
    app.register_blueprint(history_bp)
    app.register_blueprint(ocr_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(review_analysis_bp)
    app.register_blueprint(user_review_bp)



    @app.context_processor
    def inject_logged_in_admin_profile():
        """
        Makes logged-in user's profile image available in all templates.
        Used to show admin profile image in admin topbar.
        """

        logged_user_profile_image = ""
        logged_user_name = session.get("user_name", "")

        try:
            user_id = session.get("user_id")

            if user_id:
                user = UserRepository.get_user_by_id(user_id)

                if user:
                    logged_user_profile_image = user.get("profile_image", "")
                    logged_user_name = user.get("full_name", logged_user_name)

        except Exception:
            logged_user_profile_image = ""

        return {
            "logged_user_profile_image": logged_user_profile_image,
            "logged_user_name": logged_user_name
        }

    @app.errorhandler(404)
    def page_not_found(error):
        return render_template("user/404.html"), 404

    return app