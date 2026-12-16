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

    # Dien thoai Trung Quoc mau, gia tham khao
    sample_products = [
        ("OnePlus 11", "OnePlus 11 16GB/512GB", "15000000", 10),
        ("Huawei Mate 70 Pro", "Huawei Mate 70 Pro 12GB/512GB", "22000000", 8),
        ("Huawei Pura 80 Pro", "Huawei Pura 80 Pro 12GB/512GB", "25000000", 6),
        ("Xiaomi 15 Ultra", "Xiaomi 15 Ultra 16GB/512GB", "30000000", 5),
        ("Honor Magic7 Pro", "Honor Magic7 Pro 12GB/512GB", "24000000", 7),
        ("Vivo X200 Pro", "Vivo X200 Pro 16GB/512GB", "22000000", 9),
        ("OPPO Find X8 Pro", "OPPO Find X8 Pro 16GB/512GB", "23000000", 7),
        ("realme GT7 Pro", "realme GT7 Pro 12GB/256GB", "18000000", 12),
    ]
    existing_names = {p.name for p in product_dao.find_all()}
    for name, description, price, quantity in sample_products:
        if name not in existing_names:
            product_dao.insert(
                Product(
                    name=name,
                    description=description,
                    price=Decimal(price),
                    quantity=quantity,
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
