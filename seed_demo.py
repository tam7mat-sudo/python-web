"""Demo DAO: them du lieu mau vao ca 5 bang roi doc ra.

Chay: python main.py  (can MySQL trong XAMPP dang bat, da import schema.sql)
Chi them du lieu mau khi bang dang trong, chay lai khong bi trung.
"""
from decimal import Decimal

from dao import CategoryDao, OrderDao, OrderItemDao, ProductDao, UserDao
from models import Category, Order, OrderItem, Product, User


def main():
    user_dao = UserDao()
    category_dao = CategoryDao()
    product_dao = ProductDao()
    order_dao = OrderDao()
    order_item_dao = OrderItemDao()

    # 1. Them du lieu mau neu bang trong
    users = user_dao.find_all()
    if not users:
        user_dao.insert(User(email="test@example.com", password="123456", role="customer"))
        users = user_dao.find_all()
    user = users[0]

    categories = category_dao.find_all()
    if not categories:
        category_dao.insert(Category(name="Dien thoai", thumbnail=None))
        categories = category_dao.find_all()
    category = categories[0]

    products = product_dao.find_all()
    if not products:
        product_dao.insert(
            Product(
                name="OnePlus 11",
                description="OnePlus 11 16GB/512GB",
                price=Decimal("15000000"),
                quantity=10,
                view=0,
                category_id=category.id,
            )
        )
        products = product_dao.find_all()
    product = products[0]

    orders = order_dao.find_all()
    if not orders:
        order_dao.insert(Order(code="ORD001", status="pending", user_id=user.id))
        orders = order_dao.find_all()
    order = orders[0]

    order_items = order_item_dao.find_all()
    if not order_items:
        order_item_dao.insert(
            OrderItem(
                quantity=1,
                price=product.price,
                order_id=order.id,
                product_id=product.id,
            )
        )
        order_items = order_item_dao.find_all()

    # 2. Doc va in toan bo du lieu
    print("=== Users ===")
    for row in users:
        print(row)

    print("\n=== Categories ===")
    for row in categories:
        print(row)

    print("\n=== Tim category theo id ===")
    print(category_dao.find(category.id))

    print("\n=== Products ===")
    for row in products:
        print(row)

    print("\n=== Products theo category ===")
    for row in product_dao.find_by_category(category.id):
        print(row)

    print("\n=== Orders ===")
    for row in orders:
        print(row)

    print("\n=== Order items ===")
    for row in order_items:
        print(row)


if __name__ == "__main__":
    main()
