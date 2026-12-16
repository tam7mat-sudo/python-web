from db import get_connection
from models import OrderItem

_COLUMNS = "id, quantity, price, order_id, product_id"


class OrderItemDao:
    def insert(self, item: OrderItem) -> int:
        sql = (
            "INSERT INTO order_items (quantity, price, order_id, product_id) "
            "VALUES (%s, %s, %s, %s)"
        )
        values = (item.quantity, item.price, item.order_id, item.product_id)
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql, values)
                conn.commit()
                return cursor.lastrowid

    def update(self, item: OrderItem) -> bool:
        sql = (
            "UPDATE order_items SET quantity = %s, price = %s, "
            "order_id = %s, product_id = %s WHERE id = %s"
        )
        values = (item.quantity, item.price, item.order_id, item.product_id, item.id)
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql, values)
                conn.commit()
                return cursor.rowcount > 0

    def delete(self, item_id: int) -> bool:
        sql = "DELETE FROM order_items WHERE id = %s"
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql, (item_id,))
                conn.commit()
                return cursor.rowcount > 0

    def find(self, item_id: int):
        sql = f"SELECT {_COLUMNS} FROM order_items WHERE id = %s"
        with get_connection() as conn:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute(sql, (item_id,))
                row = cursor.fetchone()
                return OrderItem(**row) if row else None

    def find_all(self):
        sql = f"SELECT {_COLUMNS} FROM order_items"
        with get_connection() as conn:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute(sql)
                return [OrderItem(**row) for row in cursor.fetchall()]

    def find_by_order(self, order_id: int):
        sql = f"SELECT {_COLUMNS} FROM order_items WHERE order_id = %s"
        with get_connection() as conn:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute(sql, (order_id,))
                return [OrderItem(**row) for row in cursor.fetchall()]
