
import os
import mysql.connector
from dotenv import load_dotenv
from pathlib import Path

# Find the project folder
BASE_DIR = Path(__file__).resolve().parent

# Load environment variables from .env
ENV_FILE = BASE_DIR / ".env"
load_dotenv(ENV_FILE)

# Check whether .env exists
print("ENV file exists:", ENV_FILE.exists())

# Check credentials without displaying the password
print("Username loaded:", repr(os.getenv("DB_USER")))
print("Password loaded:", bool(os.getenv("DB_PASSWORD")))
print("Database loaded:", repr(os.getenv("DB_NAME")))


# MySQL Database Connection
def get_connection():
    try:
        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST", "127.0.0.1"),
            port=3306,
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME"),
            connection_timeout=10,
            use_pure=True
        )
        return connection

    except mysql.connector.Error as error:
        print("Database connection error:", error)
        raise


# Fetch multiple records
def fetch_all(sql, params=()):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(sql, params)
        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


# Execute INSERT, UPDATE and DELETE queries
def execute_query(sql, params=()):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(sql, params)
        connection.commit()
        return cursor.lastrowid

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


# Test database connection
if __name__ == "__main__":
    try:
        connection = get_connection()

        print("\nMySQL Connected Successfully!")

        cursor = connection.cursor()
        cursor.execute("SELECT DATABASE()")

        result = cursor.fetchone()
        print("Connected Database:", result[0])

        cursor.close()
        connection.close()

    except Exception as error:
        print("\nConnection Failed!")
        print(error)

