
from database import get_connection


def create_conversation(user_id, title="New Conversation"):
    """Create a new conversation for a user."""
    connection = get_connection()

    if connection is None:
        return None

    cursor = None

    try:
        cursor = connection.cursor()

        query = """
            INSERT INTO conversations (user_id, title)
            VALUES (%s, %s)
        """

        cursor.execute(query, (user_id, title))
        connection.commit()

        return cursor.lastrowid

    except Exception as error:
        connection.rollback()
        print("Error creating conversation:", error)
        return None

    finally:
        if cursor:
            cursor.close()
        connection.close()


def save_message(conversation_id, user_id, sender, message):
    """Save a message only if the user owns the conversation."""

    if sender not in ("user", "assistant"):
        print("Invalid sender!")
        return False

    if not isinstance(message, str) or not message.strip():
        print("Message cannot be empty!")
        return False

    connection = get_connection()

    if connection is None:
        return False

    cursor = None

    try:
        cursor = connection.cursor()

        # Insert only when this conversation belongs to the user.
        query = """
            INSERT INTO messages (conversation_id, sender, message)
            SELECT conversation_id, %s, %s
            FROM conversations
            WHERE conversation_id = %s AND user_id = %s
        """

        cursor.execute(
            query,
            (sender, message, conversation_id, user_id)
        )

        if cursor.rowcount == 0:
            connection.rollback()
            print("Access denied: Conversation not found!")
            return False

        connection.commit()
        return True

    except Exception as error:
        connection.rollback()
        print("Error saving message:", error)
        return False

    finally:
        if cursor:
            cursor.close()
        connection.close()


def get_chat_history(conversation_id, user_id):
    """Retrieve chat history only if the user owns the conversation."""

    connection = get_connection()

    if connection is None:
        return []

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        # Verify ownership first.
        cursor.execute(
            """
            SELECT conversation_id
            FROM conversations
            WHERE conversation_id = %s AND user_id = %s
            """,
            (conversation_id, user_id)
        )

        if cursor.fetchone() is None:
            print("Access denied: Conversation not found!")
            return []

        query = """
            SELECT message_id, sender, message, timestamp
            FROM messages
            WHERE conversation_id = %s
            ORDER BY timestamp ASC, message_id ASC
        """

        cursor.execute(query, (conversation_id,))
        return cursor.fetchall()

    except Exception as error:
        print("Error retrieving chat history:", error)
        return []

    finally:
        if cursor:
            cursor.close()
        connection.close()


def get_all_conversations(user_id):
    """Retrieve all conversations belonging to a user."""

    connection = get_connection()

    if connection is None:
        return []

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT conversation_id, title, created_at
            FROM conversations
            WHERE user_id = %s
            ORDER BY created_at DESC
        """

        cursor.execute(query, (user_id,))
        return cursor.fetchall()

    except Exception as error:
        print("Error retrieving conversations:", error)
        return []

    finally:
        if cursor:
            cursor.close()
        connection.close()


def delete_conversation(conversation_id, user_id):
    """Delete a conversation only if it belongs to the user."""

    connection = get_connection()

    if connection is None:
        return False

    cursor = None

    try:
        cursor = connection.cursor()

        query = """
            DELETE FROM conversations
            WHERE conversation_id = %s AND user_id = %s
        """

        cursor.execute(query, (conversation_id, user_id))
        connection.commit()

        if cursor.rowcount > 0:
            print("Conversation deleted successfully!")
            return True

        print("Access denied: Conversation not found!")
        return False

    except Exception as error:
        connection.rollback()
        print("Error deleting conversation:", error)
        return False

    finally:
        if cursor:
            cursor.close()
        connection.close()
