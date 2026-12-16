from db import get_connection
from models import Product

_COLUMNS = "id, name, description, price, quantity, view, category_id, created_at"


class ProductDao:
    def insert(self, product: Product) -> int:
        sql = (
            "INSERT INTO products (name, description, price, quantity, view, category_id) "
            "VALUES (%s, %s, %s, %s, %s, %s)"
        )
        values = (
            product.name,
            product.description,
            product.price,
            product.quantity,
            product.view,
            product.category_id,
        )
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql, values)
                conn.commit()
                return cursor.lastrowid

    def update(self, product: Product) -> bool:
        sql = (
            "UPDATE products SET name = %s, description = %s, price = %s, "
            "quantity = %s, view = %s, category_id = %s WHERE id = %s"
        )
        values = (
            product.name,
            product.description,
            product.price,
            product.quantity,
            product.view,
            product.category_id,
            product.id,
        )
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql, values)
                conn.commit()
                return cursor.rowcount > 0

    def delete(self, product_id: int) -> bool:
        sql = "DELETE FROM products WHERE id = %s"
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql, (product_id,))
                conn.commit()
                return cursor.rowcount > 0

    def find(self, product_id: int):
        sql = f"SELECT {_COLUMNS} FROM products WHERE id = %s"
        with get_connection() as conn:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute(sql, (product_id,))
                row = cursor.fetchone()
                return Product(**row) if row else None

    def find_all(self):
        sql = f"SELECT {_COLUMNS} FROM products"
        with get_connection() as conn:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute(sql)
                return [Product(**row) for row in cursor.fetchall()]

    def find_by_category(self, category_id: int):
        sql = f"SELECT {_COLUMNS} FROM products WHERE category_id = %s"
        with get_connection() as conn:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute(sql, (category_id,))
                return [Product(**row) for row in cursor.fetchall()]
