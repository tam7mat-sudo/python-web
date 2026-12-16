"""Ket noi MySQL bang driver thuan, khong dung ORM.

Doc cau hinh tu bien moi truong, mac dinh theo XAMPP:
    DB_HOST=localhost DB_PORT=3306 DB_USER=root DB_PASSWORD= DB_NAME=shop_db
"""
import os

import mysql.connector


def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "shop_db"),
    )
