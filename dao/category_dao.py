from db import get_connection
from models import Category


class CategoryDao:
    """DAO tu viet bang SQL thuan, khong ORM. Ban Python cua CategoryDao.java."""

    def insert(self, category: Category) -> int:
        sql = "INSERT INTO categories (name, thumbnail) VALUES (%s, %s)"
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql, (category.name, category.thumbnail))
                conn.commit()
                return cursor.lastrowid

    def update(self, category: Category) -> bool:
        sql = "UPDATE categories SET name = %s, thumbnail = %s WHERE id = %s"
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql, (category.name, category.thumbnail, category.id))
                conn.commit()
                return cursor.rowcount > 0

    def delete(self, category_id: int) -> bool:
        sql = "DELETE FROM categories WHERE id = %s"
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql, (category_id,))
                conn.commit()
                return cursor.rowcount > 0

    def find(self, category_id: int):
        sql = "SELECT id, name, thumbnail FROM categories WHERE id = %s"
        with get_connection() as conn:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute(sql, (category_id,))
                row = cursor.fetchone()
                return Category(**row) if row else None

    def find_all(self):
        sql = "SELECT id, name, thumbnail FROM categories"
        with get_connection() as conn:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute(sql)
                return [Category(**row) for row in cursor.fetchall()]
