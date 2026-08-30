from datetime import datetime
import os
import uuid

from flask import current_app
from werkzeug.security import generate_password_hash
from werkzeug.utils import secure_filename

from repositories.user_repository import UserRepository


class UserAdminService:
    """
    Service Layer:
    Handles admin user add, edit, delete, profile image upload,
    profile image delete, and personal detail update.
    """

    ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

    @staticmethod
    def clean_value(value):
        if value is None:
            return ""

        return str(value).strip()

    @staticmethod
    def validate_email(email):
        return "@" in email and "." in email

    @staticmethod
    def is_allowed_image(filename):
        if "." not in filename:
            return False

        extension = filename.rsplit(".", 1)[1].lower()

        return extension in UserAdminService.ALLOWED_IMAGE_EXTENSIONS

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

        if not UserAdminService.is_allowed_image(file_storage.filename):
            raise ValueError("Only PNG, JPG, JPEG, and WEBP images are allowed.")

        upload_folder = UserAdminService.get_upload_folder()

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
    def get_all_users():
        users = UserRepository.get_all_users()

        for user in users:
            if not user.get("status"):
                user["status"] = "active"

        return users

    @staticmethod
    def get_user_by_id(user_id):
        user = UserRepository.get_user_by_id(user_id)

        if user and not user.get("status"):
            user["status"] = "active"

        return user

    @staticmethod
    def add_user(form_data, files_data=None):
        full_name = UserAdminService.clean_value(form_data.get("full_name"))
        email = UserAdminService.clean_value(form_data.get("email")).lower()
        password = UserAdminService.clean_value(form_data.get("password"))
        confirm_password = UserAdminService.clean_value(form_data.get("confirm_password"))
        role = UserAdminService.clean_value(form_data.get("role")) or "user"
        status = UserAdminService.clean_value(form_data.get("status")) or "active"

        phone_number = UserAdminService.clean_value(form_data.get("phone_number"))
        country = UserAdminService.clean_value(form_data.get("country"))
        city = UserAdminService.clean_value(form_data.get("city"))
        preferred_language = UserAdminService.clean_value(form_data.get("preferred_language"))
        bio = UserAdminService.clean_value(form_data.get("bio"))

        if not full_name:
            return {
                "success": False,
                "message": "Full name is required."
            }

        if not email:
            return {
                "success": False,
                "message": "Email is required."
            }

        if not UserAdminService.validate_email(email):
            return {
                "success": False,
                "message": "Please enter a valid email address."
            }

        if not password:
            return {
                "success": False,
                "message": "Password is required."
            }

        if len(password) < 6:
            return {
                "success": False,
                "message": "Password must be at least 6 characters."
            }

        if password != confirm_password:
            return {
                "success": False,
                "message": "Password and confirm password do not match."
            }

        if role not in ["user", "admin"]:
            role = "user"

        if status not in ["active", "inactive"]:
            status = "active"

        existing_user = UserRepository.get_user_by_email(email)

        if existing_user:
            return {
                "success": False,
                "message": "This email is already registered."
            }

        profile_image_path = ""

        try:
            if files_data:
                profile_image_path = UserAdminService.save_profile_image(
                    files_data.get("profile_image")
                )
        except ValueError as error:
            return {
                "success": False,
                "message": str(error)
            }

        user_document = {
            "full_name": full_name,
            "email": email,
            "password_hash": generate_password_hash(password),
            "role": role,
            "status": status,
            "phone_number": phone_number,
            "country": country,
            "city": city,
            "preferred_language": preferred_language,
            "bio": bio,
            "profile_image": profile_image_path,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }

        UserRepository.insert_user(user_document)

        return {
            "success": True,
            "message": "User added successfully."
        }

    @staticmethod
    def update_user(user_id, form_data, files_data=None, current_admin_id=None):
        existing_user = UserRepository.get_user_by_id(user_id)

        if not existing_user:
            return {
                "success": False,
                "message": "User not found."
            }

        full_name = UserAdminService.clean_value(form_data.get("full_name"))
        email = UserAdminService.clean_value(form_data.get("email")).lower()
        password = UserAdminService.clean_value(form_data.get("password"))
        confirm_password = UserAdminService.clean_value(form_data.get("confirm_password"))
        role = UserAdminService.clean_value(form_data.get("role")) or "user"
        status = UserAdminService.clean_value(form_data.get("status")) or "active"

        phone_number = UserAdminService.clean_value(form_data.get("phone_number"))
        country = UserAdminService.clean_value(form_data.get("country"))
        city = UserAdminService.clean_value(form_data.get("city"))
        preferred_language = UserAdminService.clean_value(form_data.get("preferred_language"))
        bio = UserAdminService.clean_value(form_data.get("bio"))

        if not full_name:
            return {
                "success": False,
                "message": "Full name is required."
            }

        if not email:
            return {
                "success": False,
                "message": "Email is required."
            }

        if not UserAdminService.validate_email(email):
            return {
                "success": False,
                "message": "Please enter a valid email address."
            }

        if role not in ["user", "admin"]:
            role = "user"

        if status not in ["active", "inactive"]:
            status = "active"

        existing_email_user = UserRepository.get_user_by_email(email)

        if existing_email_user and str(existing_email_user["_id"]) != str(user_id):
            return {
                "success": False,
                "message": "Another user already uses this email."
            }

        # Prevent current logged-in admin from removing own admin access.
        if current_admin_id and str(current_admin_id) == str(user_id):
            role = "admin"
            status = "active"

        updated_document = {
            "full_name": full_name,
            "email": email,
            "role": role,
            "status": status,
            "phone_number": phone_number,
            "country": country,
            "city": city,
            "preferred_language": preferred_language,
            "bio": bio,
            "updated_at": datetime.utcnow()
        }

        # Optional password update
        if password or confirm_password:
            if len(password) < 6:
                return {
                    "success": False,
                    "message": "Password must be at least 6 characters."
                }

            if password != confirm_password:
                return {
                    "success": False,
                    "message": "Password and confirm password do not match."
                }

            updated_document["password_hash"] = generate_password_hash(password)

        # Optional image replacement
        try:
            if files_data and files_data.get("profile_image") and files_data.get("profile_image").filename:
                new_profile_image = UserAdminService.save_profile_image(
                    files_data.get("profile_image")
                )

                old_profile_image = existing_user.get("profile_image", "")

                if old_profile_image:
                    UserAdminService.delete_profile_image_file(old_profile_image)

                updated_document["profile_image"] = new_profile_image

        except ValueError as error:
            return {
                "success": False,
                "message": str(error)
            }

        UserRepository.update_user(user_id, updated_document)

        return {
            "success": True,
            "message": "User updated successfully."
        }

    @staticmethod
    def delete_user_profile_image(user_id):
        existing_user = UserRepository.get_user_by_id(user_id)

        if not existing_user:
            return {
                "success": False,
                "message": "User not found."
            }

        profile_image = existing_user.get("profile_image", "")

        if profile_image:
            UserAdminService.delete_profile_image_file(profile_image)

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

    @staticmethod
    def delete_user(user_id, current_admin_id=None):
        if current_admin_id and str(current_admin_id) == str(user_id):
            return {
                "success": False,
                "message": "You cannot delete your own admin account while logged in."
            }

        existing_user = UserRepository.get_user_by_id(user_id)

        if not existing_user:
            return {
                "success": False,
                "message": "User not found."
            }

        profile_image = existing_user.get("profile_image", "")

        if profile_image:
            UserAdminService.delete_profile_image_file(profile_image)

        UserRepository.delete_user(user_id)

        return {
            "success": True,
            "message": "User deleted successfully."
        }