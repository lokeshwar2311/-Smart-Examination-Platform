
import os
import tempfile
from pathlib import Path

import mysql.connector
import streamlit as st
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / "project.env")


def get_connection():
    try:
        config = {
            "host": os.getenv("DB_HOST"),
            "port": int(os.getenv("DB_PORT", "4000")),
            "user": os.getenv("DB_USER"),
            "password": os.getenv("DB_PASSWORD"),
            "database": os.getenv("DB_NAME", "smart_exam_db"),
            "connection_timeout": 15,
        }

        # Read Streamlit Cloud secrets if available
        try:
            secrets = st.secrets
            
            secret_mapping = {
    "DB_HOST": "host",
    "DB_PORT": "port",
    "DB_USER": "user",
    "DB_PASSWORD": "password",
    "DB_NAME": "database",
            }
            for secret_key, config_key in secret_mapping.items():
                 if secret_key in secrets:
                      config[config_key] = secrets[secret_key]
                      if "DB_PORT" in secrets:
                          config["port"] = int(secrets["DB_PORT"])

            ca_cert = secrets.get("DB_SSL_CA_CERT", None)

        except Exception:
            ca_cert = None

        # Cloud CA certificate
        if ca_cert:
            ca_file = tempfile.NamedTemporaryFile(
                mode="w",
                suffix=".pem",
                delete=False
            )

            ca_file.write(ca_cert)
            ca_file.close()

            config["ssl_ca"] = ca_file.name
            config["ssl_verify_cert"] = True
            config["ssl_verify_identity"] = True

        # Local CA certificate
        else:
            ca_path = os.getenv("DB_SSL_CA")

            if ca_path:
                config["ssl_ca"] = str(BASE_DIR / ca_path)
                config["ssl_verify_cert"] = True
                config["ssl_verify_identity"] = True

        return mysql.connector.connect(**config)

    except Exception as error:
        print("Database connection error:", error)
        raise


def fetch_all(sql, params=()):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(sql, params)
        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


def execute_query(sql, params=()):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(sql, params)
        inserted_id = cursor.lastrowid
        connection.commit()
        return inserted_id

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    try:
        connection = get_connection()
        print("TiDB MySQL Connected Successfully!")

        cursor = connection.cursor()
        cursor.execute("SELECT DATABASE()")
        print("Connected Database:", cursor.fetchone())

        cursor.close()
        connection.close()

    except Exception as error:
        print("Connection Failed!")
        print(error)

