from datetime import datetime, timedelta
import secrets
import hashlib

from werkzeug.security import generate_password_hash, check_password_hash
from pymongo.errors import DuplicateKeyError

from models.user_model import UserModel
from utils.db import MongoDBConnection


class AuthService:
    """
    Service Layer:
    Handles signup, login, logout and forgot password business logic.
    """

    @staticmethod
    def get_users_collection():
        database = MongoDBConnection.get_database()

        if database is None:
            raise ConnectionError("Database connection is not available.")

        users_collection = database["users"]

        # Unique email index prevents duplicate accounts
        users_collection.create_index("email", unique=True)

        return users_collection

    @staticmethod
    def signup_user(full_name, email, password, confirm_password):
        try:
            full_name = full_name.strip()
            email = email.strip().lower()

            if not full_name or not email or not password or not confirm_password:
                return {
                    "success": False,
                    "message": "All fields are required."
                }

            if "@" not in email or "." not in email:
                return {
                    "success": False,
                    "message": "Please enter a valid email address."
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

            users_collection = AuthService.get_users_collection()

            existing_user = users_collection.find_one({"email": email})

            if existing_user:
                return {
                    "success": False,
                    "message": "This email is already registered."
                }

            password_hash = generate_password_hash(password)

            new_user = UserModel(
                full_name=full_name,
                email=email,
                password_hash=password_hash,
                role="user"
            )

            result = users_collection.insert_one(new_user.to_dictionary())

            return {
                "success": True,
                "message": "Signup successful.",
                "user_id": str(result.inserted_id),
                "full_name": full_name,
                "email": email
            }

        except DuplicateKeyError:
            return {
                "success": False,
                "message": "This email is already registered."
            }

        except Exception as error:
            return {
                "success": False,
                "message": f"Signup failed: {str(error)}"
            }

    @staticmethod
    def login_user(email, password):
        try:
            email = email.strip().lower()

            if not email or not password:
                return {
                    "success": False,
                    "message": "Email and password are required."
                }

            users_collection = AuthService.get_users_collection()

            user = users_collection.find_one({"email": email})

            if not user:
                return {
                    "success": False,
                    "message": "Invalid email or password."
                }
            
            if user.get("status", "active") == "inactive":
                return {
                    "success": False,
                    "message": "Your account is inactive. Please contact the administrator."
                }


            is_password_correct = check_password_hash(
                user["password_hash"],
                password
            )

            if not is_password_correct:
                return {
                    "success": False,
                    "message": "Invalid email or password."
                }

            return {
                "success": True,
                "message": "Login successful.",
                "user_id": str(user["_id"]),
                "full_name": user["full_name"],
                "email": user["email"],
                "role": user.get("role", "user")
            }

        except Exception as error:
            return {
                "success": False,
                "message": f"Login failed: {str(error)}"
            }

    @staticmethod
    def create_password_reset(email):
        """
        Creates a password reset token and stores the hashed token in MongoDB.
        The plain token is returned only once to create the reset link.
        """

        try:
            email = email.strip().lower()

            if not email:
                return {
                    "success": False,
                    "message": "Email address is required."
                }

            users_collection = AuthService.get_users_collection()

            user = users_collection.find_one({"email": email})

            if not user:
                return {
                    "success": False,
                    "message": "No account was found with this email address."
                }

            reset_token = secrets.token_urlsafe(32)
            reset_token_hash = hashlib.sha256(reset_token.encode()).hexdigest()
            reset_token_expiry = datetime.utcnow() + timedelta(minutes=30)

            users_collection.update_one(
                {"email": email},
                {
                    "$set": {
                        "reset_token_hash": reset_token_hash,
                        "reset_token_expiry": reset_token_expiry
                    }
                }
            )

            return {
                "success": True,
                "message": "Password reset link created successfully.",
                "token": reset_token
            }

        except Exception as error:
            return {
                "success": False,
                "message": f"Password reset request failed: {str(error)}"
            }

    @staticmethod
    def validate_reset_token(token):
        """
        Checks whether the reset token is valid and not expired.
        """

        try:
            if not token:
                return {
                    "success": False,
                    "message": "Invalid password reset link."
                }

            users_collection = AuthService.get_users_collection()

            token_hash = hashlib.sha256(token.encode()).hexdigest()

            user = users_collection.find_one({
                "reset_token_hash": token_hash,
                "reset_token_expiry": {
                    "$gt": datetime.utcnow()
                }
            })

            if not user:
                return {
                    "success": False,
                    "message": "Password reset link is invalid or expired."
                }

            return {
                "success": True,
                "message": "Password reset link is valid.",
                "email": user["email"]
            }

        except Exception as error:
            return {
                "success": False,
                "message": f"Token validation failed: {str(error)}"
            }

    @staticmethod
    def reset_password(token, password, confirm_password):
        """
        Updates the user's password and removes reset token fields from MongoDB.
        """

        try:
            if not password or not confirm_password:
                return {
                    "success": False,
                    "message": "Password and confirm password are required."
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

            users_collection = AuthService.get_users_collection()

            token_hash = hashlib.sha256(token.encode()).hexdigest()

            user = users_collection.find_one({
                "reset_token_hash": token_hash,
                "reset_token_expiry": {
                    "$gt": datetime.utcnow()
                }
            })

            if not user:
                return {
                    "success": False,
                    "message": "Password reset link is invalid or expired."
                }

            new_password_hash = generate_password_hash(password)

            users_collection.update_one(
                {"_id": user["_id"]},
                {
                    "$set": {
                        "password_hash": new_password_hash
                    },
                    "$unset": {
                        "reset_token_hash": "",
                        "reset_token_expiry": ""
                    }
                }
            )

            return {
                "success": True,
                "message": "Password reset successful. You can now login with your new password."
            }

        except Exception as error:
            return {
                "success": False,
                "message": f"Password reset failed: {str(error)}"
            }