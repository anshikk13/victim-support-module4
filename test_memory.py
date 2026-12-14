
from database import get_connection
from memory import (
    set_memory_enabled,
    update_memory,
    get_memory,
    delete_memory
)


def run_test():

    connection = get_connection()

    if connection is None:
        print("Database connection failed!")
        return

    cursor = connection.cursor()

    try:
        cursor.execute(
            "INSERT INTO users (username) VALUES (%s)",
            ("Memory_Test_User",)
        )

        user_id = cursor.lastrowid
        connection.commit()
        print("PASS: Test user created")

    finally:
        cursor.close()
        connection.close()

    # Memory disabled by default
    assert get_memory(user_id) is None
    print("PASS: Memory disabled by default")

    # Enable memory
    assert set_memory_enabled(user_id, True)
    print("PASS: Memory enabled")

    summary = "User experienced online fraud."

    assert update_memory(user_id, summary)
    print("PASS: Memory saved")

    assert get_memory(user_id) == summary
    print("PASS: Memory retrieved correctly")

    # Update memory
    new_summary = "User experienced online fraud and saved evidence."

    assert update_memory(user_id, new_summary)
    assert get_memory(user_id) == new_summary
    print("PASS: Memory updated")

    # Disable memory and verify old summary is deleted
    assert set_memory_enabled(user_id, False)
    print("PASS: Memory disabled")

    assert get_memory(user_id) is None
    print("PASS: Disabled memory is not retrieved")

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT memory_id FROM memory_summary WHERE user_id = %s",
        (user_id,)
    )

    assert cursor.fetchone() is None
    print("PASS: Memory deleted after disabling")

    cursor.close()
    connection.close()

    # Enable again and save memory
    assert set_memory_enabled(user_id, True)
    assert update_memory(user_id, "Temporary memory for deletion test.")

    # Permanently delete memory
    assert delete_memory(user_id)
    assert get_memory(user_id) is None
    print("PASS: Permanent memory deletion")

    # Verify deletion in database
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT memory_id FROM memory_summary WHERE user_id = %s",
        (user_id,)
    )

    assert cursor.fetchone() is None
    print("PASS: Deleted memory absent from database")

    cursor.close()
    connection.close()

    # Clean up test user
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM users WHERE user_id = %s",
        (user_id,)
    )

    connection.commit()
    cursor.close()
    connection.close()

    print("PASS: Test data cleaned up")


if __name__ == "__main__":
    run_test()
