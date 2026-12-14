
from database import get_connection


def test_database():
    connection = get_connection()

    if connection is None:
        print("FAIL: Database connection failed!")
        return

    try:
        cursor = connection.cursor()

        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()

        print("\nDatabase Tables:")

        for table in tables:
            print("PASS:", table[0])

        expected_tables = {
            "users",
            "conversations",
            "messages",
            "memory_summary"
        }

        actual_tables = {table[0] for table in tables}

        if expected_tables.issubset(actual_tables):
            print("\nPASS: All required tables exist!")
        else:
            print("\nFAIL: Some tables are missing!")

        cursor.close()

    finally:
        connection.close()


if __name__ == "__main__":
    test_database()
