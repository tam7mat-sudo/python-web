"""Web E-Shop (Flask) tren mo hinh DAO da tao.

Chay: python app.py  roi mo http://127.0.0.1:5000
Can MySQL trong XAMPP dang bat, database shop_db.
Moi thao tac deu goi DAO tu viet SQL, khong dung ORM.
"""
from decimal import Decimal, InvalidOperation

from flask import Flask, redirect, render_template_string, request, url_for

from dao import CategoryDao, OrderDao, ProductDao, UserDao
from models import Category, Order, Product, User

app = Flask(__name__)
product_dao = ProductDao()
category_dao = CategoryDao()
user_dao = UserDao()
order_dao = OrderDao()

PAGE = """
<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><title>E-Shop - Python Web (DAO)</title>
<style>
body{font-family:Arial,sans-serif;margin:24px;background:#f6f7f9}
nav a{margin-right:14px;font-weight:bold;color:#0b5ed7;text-decoration:none}
table{border-collapse:collapse;background:#fff;margin:14px 0}
th,td{border:1px solid #ccc;padding:7px 12px;text-align:left}
form.add{background:#fff;padding:14px;border:1px solid #ddd;display:inline-block}
input{margin:4px;padding:6px}
button{padding:6px 14px;cursor:pointer}
.err{color:#b00020}
</style></head><body>
<h2>E-Shop - Python Web (DAO)</h2>
<nav>
<a href="/">San pham</a><a href="/categories">Danh muc</a>
<a href="/users">Nguoi dung</a><a href="/orders">Don hang</a>
</nav>
{% if error %}<p class="err">{{ error }}</p>{% endif %}
<h3>{{ title }}</h3>
<table><tr>{% for c in columns %}<th>{{ c }}</th>{% endfor %}<th></th></tr>
{% for row in rows %}
<tr>{% for cell in row %}<td>{{ cell }}</td>{% endfor %}
<td><form method="post" action="{{ delete_url }}/{{ row[0] }}"
onsubmit="return confirm('Xoa dong id={{ row[0] }}?')">
<button type="submit">Xoa</button></form></td></tr>
{% endfor %}</table>
<form class="add" method="post" action="{{ add_url }}">
{% for f in fields %}<label>{{ f }} <input name="{{ f }}"></label>{% endfor %}
<button type="submit">Them</button>
</form>
</body></html>
"""


def render(title, columns, rows, fields, add_url, delete_url, error=None):
    return render_template_string(PAGE, title=title, columns=columns, rows=rows,
                                  fields=fields, add_url=add_url,
                                  delete_url=delete_url, error=error)


@app.route("/")
def products():
    rows = [(p.id, p.name, p.description, str(p.price), p.quantity, p.category_id)
            for p in product_dao.find_all()]
    return render("San pham", ["id", "name", "description", "price", "quantity", "category_id"],
                  rows, ["name", "description", "price", "quantity", "category_id"],
                  "/products/add", "/products/delete")


@app.route("/products/add", methods=["POST"])
def add_product():
    f = request.form
    try:
        product_dao.insert(Product(
            name=f["name"], description=f["description"] or None,
            price=Decimal(f["price"]), quantity=int(f["quantity"]),
            view=0, category_id=int(f["category_id"])))
    except (InvalidOperation, ValueError, KeyError):
        return "price, quantity, category_id phai la so.", 400
    return redirect(url_for("products"))


@app.route("/products/delete/<int:row_id>", methods=["POST"])
def delete_product(row_id):
    product_dao.delete(row_id)
    return redirect(url_for("products"))


@app.route("/categories")
def categories():
    rows = [(c.id, c.name, c.thumbnail) for c in category_dao.find_all()]
    return render("Danh muc", ["id", "name", "thumbnail"], rows, ["name"],
                  "/categories/add", "/categories/delete")


@app.route("/categories/add", methods=["POST"])
def add_category():
    category_dao.insert(Category(name=request.form["name"], thumbnail=None))
    return redirect(url_for("categories"))


@app.route("/categories/delete/<int:row_id>", methods=["POST"])
def delete_category(row_id):
    category_dao.delete(row_id)
    return redirect(url_for("categories"))


@app.route("/users")
def users():
    rows = [(u.id, u.email, u.role) for u in user_dao.find_all()]
    return render("Nguoi dung", ["id", "email", "role"], rows,
                  ["email", "password", "role"], "/users/add", "/users/delete")


@app.route("/users/add", methods=["POST"])
def add_user():
    f = request.form
    user_dao.insert(User(email=f["email"], password=f["password"],
                         role=f["role"] or "customer"))
    return redirect(url_for("users"))


@app.route("/users/delete/<int:row_id>", methods=["POST"])
def delete_user(row_id):
    user_dao.delete(row_id)
    return redirect(url_for("users"))


@app.route("/orders")
def orders():
    rows = [(o.id, o.code, o.status, o.user_id, o.created_at)
            for o in order_dao.find_all()]
    return render("Don hang", ["id", "code", "status", "user_id", "created_at"],
                  rows, ["code", "status", "user_id"],
                  "/orders/add", "/orders/delete")


@app.route("/orders/add", methods=["POST"])
def add_order():
    f = request.form
    try:
        user_id = int(f["user_id"])
    except (ValueError, KeyError):
        return "user_id phai la so.", 400
    order_dao.insert(Order(code=f["code"], status=f["status"] or "pending",
                           user_id=user_id))
    return redirect(url_for("orders"))


@app.route("/orders/delete/<int:row_id>", methods=["POST"])
def delete_order(row_id):
    order_dao.delete(row_id)
    return redirect(url_for("orders"))


if __name__ == "__main__":
    app.run(debug=True, port=5000)
