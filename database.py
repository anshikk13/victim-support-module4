
import os
import mysql.connector
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "database": os.getenv("DB_NAME"),
    "port": int(os.getenv("DB_PORT", "3306"))
}


def get_connection():
    """Create and return a MySQL database connection."""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        return connection

    except mysql.connector.Error as error:
        print("Database connection failed:", error)
        return None


def test_connection():
    connection = get_connection()

    if connection:
        print("MySQL Connection Successful!")

        cursor = connection.cursor()
        cursor.execute("SELECT DATABASE()")

        result = cursor.fetchone()
        print("Connected Database:", result[0])

        cursor.close()
        connection.close()
        print("Database connection closed.")


if __name__ == "__main__":
    test_connection()
