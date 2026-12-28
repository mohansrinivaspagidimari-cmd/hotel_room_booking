import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "mohan@24",  # Change if your password is different
    "database": "hotel_booking"
}


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def execute_query(query, values=None):
    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(query, values or ())
        conn.commit()
        return True

    except Error as e:
        if conn:
            conn.rollback()
        print("Database query error:", e)
        return False

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


def fetch_all(query, values=None):
    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, values or ())
        return cursor.fetchall()

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


def fetch_one(query, values=None):
    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, values or ())
        return cursor.fetchone()

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


if __name__ == "__main__":
    try:
        conn = get_connection()
        print("MySQL Connected Successfully!")
        conn.close()

    except Error as e:
        print("Connection Failed!")
        print(e)