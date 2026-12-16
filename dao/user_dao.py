from db import get_connection
from models import User


class UserDao:
    def insert(self, user: User) -> int:
        sql = "INSERT INTO users (email, password, role) VALUES (%s, %s, %s)"
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql, (user.email, user.password, user.role))
                conn.commit()
                return cursor.lastrowid

    def update(self, user: User) -> bool:
        sql = "UPDATE users SET email = %s, password = %s, role = %s WHERE id = %s"
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql, (user.email, user.password, user.role, user.id))
                conn.commit()
                return cursor.rowcount > 0

    def delete(self, user_id: int) -> bool:
        sql = "DELETE FROM users WHERE id = %s"
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql, (user_id,))
                conn.commit()
                return cursor.rowcount > 0

    def find(self, user_id: int):
        sql = "SELECT id, email, password, role FROM users WHERE id = %s"
        with get_connection() as conn:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute(sql, (user_id,))
                row = cursor.fetchone()
                return User(**row) if row else None

    def find_all(self):
        sql = "SELECT id, email, password, role FROM users"
        with get_connection() as conn:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute(sql)
                return [User(**row) for row in cursor.fetchall()]
