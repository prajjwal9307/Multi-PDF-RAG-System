
def get_chat_history(messages, k=5):

    history = []

    recent_messages = messages[-k:]

    for msg in recent_messages:

        role = msg["role"]

        if role == "user":

            history.append(
                f"User: {msg['content']}"
            )

        else:

            history.append(
                f"Assistant: {msg['content']}"
            )

    return "\n".join(history)