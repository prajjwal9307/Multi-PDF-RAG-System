from datetime import datetime, timezone

from utils.database import sessions_collection


def get_saved_sessions(user_id):

    sessions = sessions_collection.find(
        {
            "user_id": user_id
        },
        {
            "session_name": 1,
            "_id": 0
        }
    ).sort("updated_at", -1)

    return [
        session["session_name"]
        for session in sessions
    ]


def save_chat_history(
        user_id,
        session_name,
        messages
):

    sessions_collection.update_one(

        {
            "user_id": user_id,
            "session_name": session_name
        },

        {
            "$set": {
                "messages": messages,
                "updated_at": datetime.now(timezone.utc)
            },

            "$setOnInsert": {
                "created_at": datetime.now(timezone.utc)
            }
        },

        upsert=True
    )


def load_chat_history(
        user_id,
        session_name
):

    session = sessions_collection.find_one(
        {
            "user_id": user_id,
            "session_name": session_name
        }
    )

    if session:

        return session.get("messages", [])

    return []


def delete_session(
        user_id,
        session_name
):

    sessions_collection.delete_one(
        {
            "user_id": user_id,
            "session_name": session_name
        }
    )