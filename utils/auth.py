import bcrypt

from pymongo.errors import DuplicateKeyError

from utils.database import users_collection


def register_user(name, email, password):

    name = name.strip()
    email = email.strip().lower()

    if not name or not email or not password:
        return False, "All fields are required."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    hashed_password = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    )

    user = {
        "name": name,
        "email": email,
        "password": hashed_password
    }

    try:

        result = users_collection.insert_one(user)

        return True, "Account created successfully."

    except DuplicateKeyError:

        return False, "Email already registered."

    except Exception:

        return False, "Registration failed. Please try again."


def login_user(email, password):

    email = email.strip().lower()

    user = users_collection.find_one({
        "email": email
    })

    if not user:
        return False, None

    try:

        is_valid = bcrypt.checkpw(
            password.encode("utf-8"),
            user["password"]
        )

        if is_valid:

            return True, {
                "user_id": str(user["_id"]),
                "name": user["name"],
                "email": user["email"]
            }

    except Exception:

        return False, None

    return False, None