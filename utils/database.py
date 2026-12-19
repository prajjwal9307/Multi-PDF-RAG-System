import os

from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")

if not MONGO_URI:
    raise ValueError("MONGO_URI is missing in .env file")


client = MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000
)

# Check MongoDB connection
client.admin.command("ping")

db = client["document_assistant"]

users_collection = db["users"]

sessions_collection = db["sessions"]


# Unique email for every user
users_collection.create_index(
    "email",
    unique=True
)


# Unique session name for each user
sessions_collection.create_index(
    [
        ("user_id", 1),
        ("session_name", 1)
    ],
    unique=True
)

