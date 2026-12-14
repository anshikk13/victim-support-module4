
from database import get_connection


def set_memory_enabled(user_id, enabled):
    """Enable or disable memory with user consent."""

    if not isinstance(enabled, bool):
        return False

    connection = get_connection()

    if connection is None:
        return False

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute(
            "UPDATE users SET memory_enabled = %s WHERE user_id = %s",
            (enabled, user_id)
        )

        if cursor.rowcount == 0:
            cursor.execute(
                "SELECT user_id FROM users WHERE user_id = %s",
                (user_id,)
            )

            if cursor.fetchone() is None:
                connection.rollback()
                return False

        # Disabling memory also deletes the old summary.
        if not enabled:
            cursor.execute(
                "DELETE FROM memory_summary WHERE user_id = %s",
                (user_id,)
            )

        connection.commit()
        return True

    except Exception as error:
        connection.rollback()
        print("Error updating memory setting:", error)
        return False

    finally:
        if cursor:
            cursor.close()
        connection.close()


def update_memory(user_id, summary):
    """Save or update a user's memory summary."""

    if not isinstance(summary, str) or not summary.strip():
        print("Memory summary cannot be empty!")
        return False

    connection = get_connection()

    if connection is None:
        return False

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT memory_enabled FROM users WHERE user_id = %s",
            (user_id,)
        )

        user = cursor.fetchone()

        if user is None or not user[0]:
            print("Memory is not enabled for this user.")
            return False

        query = """
            INSERT INTO memory_summary (user_id, summary)
            VALUES (%s, %s)
            ON DUPLICATE KEY UPDATE summary = VALUES(summary)
        """

        cursor.execute(query, (user_id, summary.strip()))
        connection.commit()

        print("Memory updated successfully!")
        return True

    except Exception as error:
        connection.rollback()
        print("Error updating memory:", error)
        return False

    finally:
        if cursor:
            cursor.close()
        connection.close()


def get_memory(user_id):
    """Retrieve memory only when the user has enabled it."""

    connection = get_connection()

    if connection is None:
        return None

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT memory_enabled FROM users WHERE user_id = %s",
            (user_id,)
        )

        user = cursor.fetchone()

        if user is None or not user[0]:
            return None

        cursor.execute(
            "SELECT summary FROM memory_summary WHERE user_id = %s",
            (user_id,)
        )

        result = cursor.fetchone()
        return result[0] if result else None

    except Exception as error:
        print("Error retrieving memory:", error)
        return None

    finally:
        if cursor:
            cursor.close()
        connection.close()


def delete_memory(user_id):
    """Permanently delete a user's saved memory."""

    connection = get_connection()

    if connection is None:
        return False

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT user_id FROM users WHERE user_id = %s",
            (user_id,)
        )

        if cursor.fetchone() is None:
            return False

        cursor.execute(
            "DELETE FROM memory_summary WHERE user_id = %s",
            (user_id,)
        )

        connection.commit()
        print("Memory deleted successfully!")
        return True

    except Exception as error:
        connection.rollback()
        print("Error deleting memory:", error)
        return False

    finally:
        if cursor:
            cursor.close()
        connection.close()
