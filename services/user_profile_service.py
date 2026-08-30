from datetime import datetime
import os
import uuid

from flask import current_app
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

from repositories.user_repository import UserRepository


class UserProfileService:
    """
    Service Layer:
    Handles logged-in user's profile update, image upload, image delete,
    and optional password change.

    Important:
    Password is changed only if user enters new_password or confirm_password.
    If browser auto-fills current_password only, it will be ignored.
    """

    ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

    @staticmethod
    def clean_value(value):
        if value is None:
            return ""

        return str(value).strip()

    @staticmethod
    def is_allowed_image(filename):
        if "." not in filename:
            return False

        extension = filename.rsplit(".", 1)[1].lower()

        return extension in UserProfileService.ALLOWED_IMAGE_EXTENSIONS

    @staticmethod
    def get_upload_folder():
        upload_folder = os.path.join(
            current_app.static_folder,
            "uploads",
            "user_profiles"
        )

        os.makedirs(upload_folder, exist_ok=True)

        return upload_folder

    @staticmethod
    def save_profile_image(file_storage):
        if not file_storage:
            return ""

        if file_storage.filename == "":
            return ""

        if not UserProfileService.is_allowed_image(file_storage.filename):
            raise ValueError("Only PNG, JPG, JPEG, and WEBP images are allowed.")

        upload_folder = UserProfileService.get_upload_folder()

        original_filename = secure_filename(file_storage.filename)
        extension = original_filename.rsplit(".", 1)[1].lower()

        unique_filename = f"{uuid.uuid4().hex}.{extension}"

        file_path = os.path.join(upload_folder, unique_filename)

        file_storage.save(file_path)

        return f"uploads/user_profiles/{unique_filename}"

    @staticmethod
    def delete_profile_image_file(profile_image_path):
        if not profile_image_path:
            return

        full_path = os.path.join(
            current_app.static_folder,
            profile_image_path.replace("/", os.sep)
        )

        if os.path.exists(full_path):
            os.remove(full_path)

    @staticmethod
    def get_profile(user_id):
        if not user_id:
            return None

        return UserRepository.get_user_by_id(user_id)

    @staticmethod
    def update_profile(user_id, form_data, files_data=None):
        existing_user = UserRepository.get_user_by_id(user_id)

        if not existing_user:
            return {
                "success": False,
                "message": "User profile not found."
            }

        full_name = UserProfileService.clean_value(form_data.get("full_name"))
        phone_number = UserProfileService.clean_value(form_data.get("phone_number"))
        country = UserProfileService.clean_value(form_data.get("country"))
        city = UserProfileService.clean_value(form_data.get("city"))
        preferred_language = UserProfileService.clean_value(form_data.get("preferred_language"))
        bio = UserProfileService.clean_value(form_data.get("bio"))

        current_password = UserProfileService.clean_value(form_data.get("current_password"))
        new_password = UserProfileService.clean_value(form_data.get("new_password"))
        confirm_password = UserProfileService.clean_value(form_data.get("confirm_password"))

        if not full_name:
            return {
                "success": False,
                "message": "Full name is required."
            }

        updated_document = {
            "full_name": full_name,
            "phone_number": phone_number,
            "country": country,
            "city": city,
            "preferred_language": preferred_language,
            "bio": bio,
            "updated_at": datetime.utcnow()
        }

        # -------------------------------------------------
        # Password change is optional.
        # Only change password if new password fields are used.
        # Browser auto-filled current_password alone is ignored.
        # -------------------------------------------------
        wants_to_change_password = bool(new_password or confirm_password)

        if wants_to_change_password:
            if not current_password:
                return {
                    "success": False,
                    "message": "Current password is required to change password."
                }

            existing_password_hash = existing_user.get("password_hash", "")

            if not check_password_hash(existing_password_hash, current_password):
                return {
                    "success": False,
                    "message": "Current password is incorrect."
                }

            if not new_password:
                return {
                    "success": False,
                    "message": "New password is required."
                }

            if len(new_password) < 6:
                return {
                    "success": False,
                    "message": "New password must be at least 6 characters."
                }

            if new_password != confirm_password:
                return {
                    "success": False,
                    "message": "New password and confirm password do not match."
                }

            updated_document["password_hash"] = generate_password_hash(new_password)

        # Optional profile image replacement
        try:
            if files_data and files_data.get("profile_image") and files_data.get("profile_image").filename:
                new_profile_image = UserProfileService.save_profile_image(
                    files_data.get("profile_image")
                )

                old_profile_image = existing_user.get("profile_image", "")

                if old_profile_image:
                    UserProfileService.delete_profile_image_file(old_profile_image)

                updated_document["profile_image"] = new_profile_image

        except ValueError as error:
            return {
                "success": False,
                "message": str(error)
            }

        UserRepository.update_user(user_id, updated_document)

        return {
            "success": True,
            "message": "Profile updated successfully."
        }

    @staticmethod
    def delete_profile_image(user_id):
        existing_user = UserRepository.get_user_by_id(user_id)

        if not existing_user:
            return {
                "success": False,
                "message": "User profile not found."
            }

        profile_image = existing_user.get("profile_image", "")

        if profile_image:
            UserProfileService.delete_profile_image_file(profile_image)

        UserRepository.update_user(
            user_id,
            {
                "profile_image": "",
                "updated_at": datetime.utcnow()
            }
        )

        return {
            "success": True,
            "message": "Profile image deleted successfully."
        }