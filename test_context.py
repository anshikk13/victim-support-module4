from database import get_connection
from chat_history import create_conversation, save_message
from memory import set_memory_enabled, update_memory
from context_manager import build_chat_context


def run_test():
    connection = get_connection()

    if connection is None:
        print("Database connection failed!")
        return

    cursor = connection.cursor()

    try:
        cursor.execute(
            "INSERT INTO users (username, memory_enabled) VALUES (%s, %s)",
            ("Context_Test_User", False)
        )
        user_id = cursor.lastrowid
        connection.commit()
        print("PASS: Test user created")
    finally:
        cursor.close()
        connection.close()

    conversation_id = create_conversation(user_id, "Context Test")

    if conversation_id is None:
        print("FAIL: Conversation creation")
        return

    print("PASS: Conversation created")

    save_message(conversation_id, user_id, "user", "I experienced online fraud.")
    save_message(conversation_id, user_id, "assistant", "Please preserve your evidence.")
    print("PASS: Messages saved")

    set_memory_enabled(user_id, True)
    update_memory(user_id, "User experienced online fraud.")

    context = build_chat_context(user_id, conversation_id)

    if context and len(context["recent_messages"]) == 2:
        print("PASS: Recent messages retrieved")
    else:
        print("FAIL: Recent messages retrieval")

    if context and context["memory"]:
        print("PASS: Long-term memory retrieved")
    else:
        print("FAIL: Long-term memory retrieval")

    invalid_context = build_chat_context(user_id + 9999, conversation_id)

    if invalid_context is None:
        print("PASS: Unauthorized access blocked")
    else:
        print("FAIL: Unauthorized access check")

    if context:
        print("\nCombined AI Context:")
        print("Memory:", context["memory"])

        for message in context["recent_messages"]:
            print(message["sender"], ":", message["message"])

    connection = get_connection()

    if connection:
        cursor = connection.cursor()
        cursor.execute("DELETE FROM users WHERE user_id = %s", (user_id,))
        connection.commit()
        cursor.close()
        connection.close()
        print("\nPASS: Test data cleaned up")


if __name__ == "__main__":
    run_test()
