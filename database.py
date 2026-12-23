
import streamlit as st
import mysql.connector


def get_connection():
    config = {
        "host": st.secrets["DB_HOST"],
        "port": int(st.secrets["DB_PORT"]),
        "user": st.secrets["DB_USER"],
        "password": st.secrets["DB_PASSWORD"],
        "database": st.secrets["DB_NAME"],
        "ssl_ca": "/etc/ssl/certs/ca-certificates.crt",
        "ssl_verify_cert": True,
        "ssl_verify_identity": True,
        "connection_timeout": 20
    }

    return mysql.connector.connect(**config)


def fetch_all(query, params=None):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(query, params or ())
        return cursor.fetchall()
    finally:
        cursor.close()
        connection.close()


def fetch_one(query, params=None):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(query, params or ())
        return cursor.fetchone()
    finally:
        cursor.close()
        connection.close()


def execute_query(query, params=None):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(query, params or ())
        connection.commit()
        return cursor.lastrowid
    finally:
        cursor.close()
        connection.close()

