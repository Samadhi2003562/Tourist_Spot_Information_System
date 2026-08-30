from datetime import datetime


class UserModel:
    """
    User Model:
    Represents the user document structure stored in MongoDB.
    """

    def __init__(self, full_name, email, password_hash, role="user"):
        self.full_name = full_name
        self.email = email
        self.password_hash = password_hash
        self.role = role
        self.created_at = datetime.utcnow()

    def to_dictionary(self):
        return {
            "full_name": self.full_name,
            "email": self.email,
            "password_hash": self.password_hash,
            "role": self.role,
            "created_at": self.created_at
        }