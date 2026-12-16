from db import get_connection
from models import Order

_COLUMNS = "id, code, status, user_id, created_at"


class OrderDao:
    def insert(self, order: Order) -> int:
        sql = "INSERT INTO orders (code, status, user_id) VALUES (%s, %s, %s)"
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql, (order.code, order.status, order.user_id))
                conn.commit()
                return cursor.lastrowid

    def update(self, order: Order) -> bool:
        sql = "UPDATE orders SET code = %s, status = %s, user_id = %s WHERE id = %s"
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql, (order.code, order.status, order.user_id, order.id))
                conn.commit()
                return cursor.rowcount > 0

    def delete(self, order_id: int) -> bool:
        sql = "DELETE FROM orders WHERE id = %s"
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql, (order_id,))
                conn.commit()
                return cursor.rowcount > 0

    def find(self, order_id: int):
        sql = f"SELECT {_COLUMNS} FROM orders WHERE id = %s"
        with get_connection() as conn:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute(sql, (order_id,))
                row = cursor.fetchone()
                return Order(**row) if row else None

    def find_all(self):
        sql = f"SELECT {_COLUMNS} FROM orders"
        with get_connection() as conn:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute(sql)
                return [Order(**row) for row in cursor.fetchall()]
