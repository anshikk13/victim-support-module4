
from database import get_connection


def build_chat_context(user_id, conversation_id, limit=10):
    """Build AI context using recent messages and consented memory."""

    if not isinstance(limit, int) or isinstance(limit, bool) or limit < 1 or limit > 50:
        raise ValueError("Limit must be between 1 and 50.")

    connection = get_connection()

    if connection is None:
        return None

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        # Verify conversation ownership.
        cursor.execute(
            """
            SELECT conversation_id
            FROM conversations
            WHERE conversation_id = %s AND user_id = %s
            """,
            (conversation_id, user_id)
        )

        if cursor.fetchone() is None:
            print("Conversation not found or access denied.")
            return None

        # Retrieve recent messages.
        cursor.execute(
            """
            SELECT message_id, sender, message, timestamp
            FROM (
                SELECT message_id, sender, message, timestamp
                FROM messages
                WHERE conversation_id = %s
                ORDER BY message_id DESC
                LIMIT %s
            ) AS recent_messages
            ORDER BY message_id ASC
            """,
            (conversation_id, limit)
        )

        messages = cursor.fetchall()

        # Retrieve memory only if the user has enabled it.
        cursor.execute(
            """
            SELECT ms.summary
            FROM users AS u
            LEFT JOIN memory_summary AS ms
                ON u.user_id = ms.user_id
            WHERE u.user_id = %s
              AND u.memory_enabled = TRUE
            """,
            (user_id,)
        )

        memory_result = cursor.fetchone()
        saved_memory = memory_result["summary"] if memory_result else None

        return {
            "user_id": user_id,
            "conversation_id": conversation_id,
            "memory": saved_memory,
            "recent_messages": messages
        }

    except Exception as error:
        print("Context retrieval error:", error)
        return None

    finally:
        if cursor:
            cursor.close()

        connection.close()
