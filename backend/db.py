import os
import mysql.connector


def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "db"),
        port=int(os.getenv("DB_PORT", 3306)),
        database=os.getenv("DB_NAME", "rpo_db"),
        user=os.getenv("DB_USER", "rpo_user"),
        password=os.getenv("DB_PASSWORD", "rpo_pass"),
    )