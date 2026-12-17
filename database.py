
import os
from pathlib import Path

import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv

# Find project folder
BASE_DIR = Path(__file__).resolve().parent

# Load local environment variables
load_dotenv(BASE_DIR / ".env")


# Get Supabase connection settings
def get_connection():
    try:
        # Streamlit Cloud Secrets
        try:
            import streamlit as st
            database_url = st.secrets.get("DATABASE_URL", "")
        except Exception:
            database_url = ""

        # Local environment fallback
        if not database_url:
            database_url = os.getenv("DATABASE_URL", "")

        if database_url:
            connection = psycopg.connect(
                database_url,
                row_factory=dict_row,
                sslmode="require",
                connect_timeout=10
            )
        else:
            connection = psycopg.connect(
                host=os.getenv("DB_HOST"),
                port=os.getenv("DB_PORT", "5432"),
                user=os.getenv("DB_USER"),
                password=os.getenv("DB_PASSWORD"),
                dbname=os.getenv("DB_NAME", "postgres"),
                sslmode="require",
                connect_timeout=10,
                row_factory=dict_row
            )

        return connection

    except Exception as error:
        print("Database connection error:", error)
        raise


# Fetch multiple records
def fetch_all(sql, params=()):
    connection = get_connection()
    cursor = connection.cursor()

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

        inserted_id = None

        # PostgreSQL equivalent of MySQL lastrowid
        if sql.strip().upper().startswith("INSERT"):
            cursor.execute("SELECT LASTVAL()")
            result = cursor.fetchone()
            inserted_id = result["lastval"]

        connection.commit()
        return inserted_id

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

        print("\nSupabase PostgreSQL Connected Successfully!")

        cursor = connection.cursor()
        cursor.execute("SELECT current_database()")

        result = cursor.fetchone()
        print("Connected Database:", result["current_database"])

        cursor.close()
        connection.close()

    except Exception as error:
        print("\nConnection Failed!")
        print(error)
