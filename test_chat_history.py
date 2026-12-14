
from database import get_connection
from chat_history import (
    create_conversation,
    save_message,
    get_chat_history,
    get_all_conversations,
    delete_conversation
)


def run_test():
    connection = get_connection()

    if connection is None:
        print("FAIL: Database connection")
        return

    cursor = connection.cursor()
    user1_id = None
    user2_id = None

    try:
        cursor.execute(
            "INSERT INTO users (username) VALUES (%s)",
            ("Test_User_Module4_A",)
        )
        user1_id = cursor.lastrowid

        cursor.execute(
            "INSERT INTO users (username) VALUES (%s)",
            ("Test_User_Module4_B",)
        )
        user2_id = cursor.lastrowid

        connection.commit()
        print("PASS: Two test users created")

    finally:
        cursor.close()
        connection.close()

    try:
        # Create separate conversations
        conversation1 = create_conversation(
            user1_id, "User 1 Conversation"
        )

        conversation2 = create_conversation(
            user2_id, "User 2 Conversation"
        )

        if conversation1 and conversation2:
            print("PASS: Conversations created")
        else:
            print("FAIL: Conversation creation")
            return

        # User 1 saves messages in their own conversation
        result1 = save_message(
            conversation1, user1_id,
            "user", "Hello, I need help."
        )

        result2 = save_message(
            conversation1, user1_id,
            "assistant", "Hello! How can I help you?"
        )

        if result1 and result2:
            print("PASS: Messages saved")
        else:
            print("FAIL: Message saving")

        # User 1 retrieves their own history
        history = get_chat_history(conversation1, user1_id)

        if len(history) == 2:
            print("PASS: Own chat history retrieval")
        else:
            print("FAIL: Own chat history retrieval")

        # User 1 must not read User 2's conversation
        unauthorized_history = get_chat_history(
            conversation2, user1_id
        )

        if unauthorized_history == []:
            print("PASS: Unauthorized history access blocked")
        else:
            print("FAIL: Unauthorized history access")

        # User 1 must not save messages in User 2's conversation
        unauthorized_save = save_message(
            conversation2, user1_id,
            "user", "Unauthorized message"
        )

        if unauthorized_save is False:
            print("PASS: Unauthorized message saving blocked")
        else:
            print("FAIL: Unauthorized message saving")

        # User 2's conversation should still be empty
        user2_history = get_chat_history(
            conversation2, user2_id
        )

        if len(user2_history) == 0:
            print("PASS: Other user's chat remains unchanged")
        else:
            print("FAIL: Other user's chat was modified")

        # User 1 must not delete User 2's conversation
        unauthorized_delete = delete_conversation(
            conversation2, user1_id
        )

        if unauthorized_delete is False:
            print("PASS: Unauthorized deletion blocked")
        else:
            print("FAIL: Unauthorized deletion")

        # User 1 can retrieve their own conversation list
        conversations = get_all_conversations(user1_id)

        if any(
            c["conversation_id"] == conversation1
            for c in conversations
        ):
            print("PASS: Own conversations retrieval")
        else:
            print("FAIL: Own conversations retrieval")

        # User 1 can delete their own conversation
        if delete_conversation(conversation1, user1_id):
            print("PASS: Own conversation deletion")
        else:
            print("FAIL: Own conversation deletion")

    finally:
        # Clean up both users and their remaining conversations
        connection = get_connection()

        if connection:
            cursor = connection.cursor()

            cursor.execute(
                "DELETE FROM users WHERE user_id IN (%s, %s)",
                (user1_id, user2_id)
            )

            connection.commit()
            cursor.close()
            connection.close()

            print("PASS: Test data cleaned up")


if __name__ == "__main__":
    run_test()
