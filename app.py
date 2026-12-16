"""Web E-Shop (Flask) tren mo hinh DAO da tao.

Chay: python app.py  roi mo http://127.0.0.1:5000
Dang nhap mac dinh: admin@eshop.local / admin123
Can MySQL trong XAMPP dang bat, database shop_db.
Moi thao tac deu goi DAO tu viet SQL, khong dung ORM.
"""
import csv
import io
import os
from decimal import Decimal, InvalidOperation

from flask import (Flask, Response, flash, redirect,
                   render_template_string, request, session, url_for)

from dao import CategoryDao, OrderDao, OrderItemDao, ProductDao, UserDao
from models import Category, Order, Product, User

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "e-shop-dao-secret")
product_dao = ProductDao()
category_dao = CategoryDao()
user_dao = UserDao()
order_dao = OrderDao()
order_item_dao = OrderItemDao()

ADMIN_EMAIL = "admin@eshop.local"
ADMIN_PASSWORD = "admin123"

STYLE = """
<style>
*{box-sizing:border-box}
body{font-family:'Segoe UI',Arial,sans-serif;margin:0;background:linear-gradient(135deg,#eef2ff,#fdf2f8 55%,#ecfeff);color:#1c2733}
.layout{display:flex;min-height:100vh}
.sidebar{width:210px;background:linear-gradient(180deg,#2563eb,#7c3aed 60%,#db2777);color:#fff;
padding:20px 14px;display:flex;flex-direction:column;gap:6px}
.sidebar .logo{font-size:26px;font-weight:700;margin:0 6px 4px}
.sidebar .sub{opacity:.85;font-size:13px;margin:0 6px 18px}
.sidebar a{color:#fff;text-decoration:none;font-weight:600;padding:10px 12px;border-radius:8px}
.sidebar a:hover{background:rgba(255,255,255,.18)}
.sidebar .spacer{flex:1}
.sidebar .who{font-size:13px;opacity:.9;margin:0 6px}
main{flex:1;padding:24px 28px}
table{border-collapse:collapse;background:#fff;margin:14px 0;min-width:640px;
box-shadow:0 1px 4px rgba(0,0,0,.08);border-radius:8px;overflow:hidden}
th{background:linear-gradient(90deg,#2563eb,#7c3aed);color:#fff}
th,td{padding:9px 14px;text-align:left;border-bottom:1px solid #e3e8ef}
tr:hover td{background:#f2f7ff}
form.add{background:#fff;padding:16px;border-radius:8px;display:inline-block;
box-shadow:0 1px 4px rgba(0,0,0,.08)}
input{margin:4px;padding:7px;border:1px solid #c9d4e0;border-radius:6px}
button{padding:7px 16px;cursor:pointer;border:0;border-radius:6px;
background:linear-gradient(90deg,#2563eb,#db2777);color:#fff;font-weight:600;transition:.15s}
button:hover{filter:brightness(1.15);transform:translateY(-1px)}
.cards{display:flex;gap:14px;flex-wrap:wrap;margin:6px 0 18px}
.card{background:#fff;border-radius:10px;padding:16px 20px;min-width:150px;flex:1;
box-shadow:0 1px 4px rgba(0,0,0,.08);text-align:center}
.card{transition:.15s}.card:hover{transform:translateY(-3px)}
.card .num{font-size:28px;font-weight:700;color:#2563eb}
.card:nth-child(1){border-top:5px solid #2563eb}.card:nth-child(1) .num{color:#2563eb}
.card:nth-child(2){border-top:5px solid #0891b2}.card:nth-child(2) .num{color:#0891b2}
.card:nth-child(3){border-top:5px solid #7c3aed}.card:nth-child(3) .num{color:#7c3aed}
.card:nth-child(4){border-top:5px solid #db2777}.card:nth-child(4) .num{color:#db2777}
.card:nth-child(5){border-top:5px solid #ea580c}.card:nth-child(5) .num{color:#ea580c}
.card:nth-child(6){border-top:5px solid #16a34a}.card:nth-child(6) .num{color:#16a34a}
.flash{background:#dcfce7;border:1px solid #86efac;color:#166534;border-radius:8px;
padding:10px 14px;margin:0 0 14px;font-weight:600}
.search{width:320px;padding:9px 12px;border:1px solid #c9d4e0;border-radius:999px;margin:4px 0 6px}
.bar-row{display:flex;align-items:center;gap:10px;margin:7px 0;font-size:14px}
.bar-row .name{width:170px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.bar{flex:1;background:#e5e7eb;border-radius:999px;height:14px;overflow:hidden}
.bar i{display:block;height:100%;border-radius:999px;
background:linear-gradient(90deg,#2563eb,#7c3aed,#db2777)}
.edit-btn{display:inline-block;padding:6px 12px;border-radius:6px;background:#f59e0b;
color:#fff;text-decoration:none;font-weight:600;margin-right:6px}
.edit-btn:hover{filter:brightness(1.1)}
.card .lbl{color:#5a6b7c;margin-top:4px}
.boxes{display:flex;gap:14px;flex-wrap:wrap}
.box{background:#fff;border-radius:10px;padding:16px 20px;flex:1;min-width:260px;
box-shadow:0 1px 4px rgba(0,0,0,.08)}
.box h4{margin:0 0 10px}
.box ul{margin:0;padding-left:18px;line-height:1.7}
.box a{display:inline-block;margin:4px 6px 4px 0;padding:7px 14px;border:1px solid #cfe0f5;
border-radius:999px;color:#0b5ed7;text-decoration:none;font-weight:600}
.box a:hover{background:#0b5ed7;color:#fff}
.login-wrap{display:flex;align-items:center;justify-content:center;min-height:100vh}
.login{background:linear-gradient(180deg,#fff,#fdf2f8);border-radius:12px;padding:30px 34px;width:360px;
box-shadow:0 4px 18px rgba(0,0,0,.12)}
.login h2{margin:0 0 6px}
.login p{color:#5a6b7c;margin:0 0 16px}
.login label{display:block;margin:10px 0 4px;font-weight:600}
.login input{width:100%;margin:0;padding:9px}
.login button{width:100%;margin-top:16px;padding:10px}
.err{color:#b00020}
</style>
"""

SIDEBAR = """
<div class="sidebar">
<div class="logo">e_shop</div>
<p class="sub">Quản lý bán hàng<br>DAO viết tay, không ORM</p>
<a href="/">Tổng quan</a>
<a href="/products">Sản phẩm</a>
<a href="/categories">Danh mục</a>
<a href="/users">Người dùng</a>
<a href="/orders">Đơn hàng</a>
<div class="spacer"></div>
<p class="who">{{ session.get('email','') }}<br>(Quản trị viên)</p>
<a href="/logout">Đăng xuất</a>
</div>
"""

PAGE = """
<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><title>e_shop - Python Web (DAO)</title>
""" + STYLE + """
</head><body>
<div class="layout">
""" + SIDEBAR + """
<main>
{% for msg in get_flashed_messages() %}<p class="flash">{{ msg }}</p>{% endfor %}
{% if error %}<p class="err">{{ error }}</p>{% endif %}
<h3>{{ title }}</h3>
<input class="search" id="search" placeholder="Tìm kiếm trong bảng..." onkeyup="locBang()">
<table><tr>{% for c in columns %}<th>{{ c }}</th>{% endfor %}<th></th></tr>
{% for row in rows %}
<tr>{% for cell in row %}<td>{{ cell }}</td>{% endfor %}
<td style="white-space:nowrap"><a class="edit-btn" href="{{ edit_url }}/{{ row[0] }}">Sửa</a><form method="post" action="{{ delete_url }}/{{ row[0] }}" style="display:inline"
onsubmit="return confirm('Xóa dòng id={{ row[0] }}?')">
<button type="submit">Xóa</button></form></td></tr>
{% endfor %}</table>
<form class="add" method="post" action="{{ add_url }}">
{% for f in fields %}<label>{{ f }} <input name="{{ f }}"></label>{% endfor %}
<button type="submit">Thêm</button>
</form>
</main>
</div>
<script>
function locBang(){
  var q=document.getElementById('search').value.toLowerCase();
  document.querySelectorAll('table tr').forEach(function(tr,i){
    if(i===0)return;
    tr.style.display=tr.textContent.toLowerCase().includes(q)?'':'none';
  });
}
</script>
</body></html>
"""

DASHBOARD = """
<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><title>e_shop - Tổng quan</title>
""" + STYLE + """
</head><body>
<div class="layout">
""" + SIDEBAR + """
<main>
{% for msg in get_flashed_messages() %}<p class="flash">{{ msg }}</p>{% endfor %}
<h3>Tổng quan quản trị</h3>
<div class="cards">
{% for lbl, num in cards %}
<div class="card"><div class="num">{{ num }}</div><div class="lbl">{{ lbl }}</div></div>
{% endfor %}
</div>
<div class="boxes">
<div class="box"><h4>Sản phẩm sắp hết hàng</h4><ul>
{% for line in low_stock %}<li>{{ line }}</li>{% else %}<li>(trống)</li>{% endfor %}
</ul></div>
<div class="box"><h4>Sản phẩm xem nhiều nhất</h4><ul>
{% for line in most_viewed %}<li>{{ line }}</li>{% else %}<li>(trống)</li>{% endfor %}
</ul></div>
<div class="box"><h4>Đơn hàng gần đây</h4><ul>
{% for line in recent_orders %}<li>{{ line }}</li>{% else %}<li>(trống)</li>{% endfor %}
</ul></div>
<div class="box"><h4>Tồn kho theo sản phẩm</h4>
{% for name, qty, pct in chart %}
<div class="bar-row"><span class="name">{{ name }}</span>
<span class="bar"><i style="width:{{ pct }}%"></i></span><b>{{ qty }}</b></div>
{% else %}<p>(trống)</p>{% endfor %}
</div>
<div class="box"><h4>Dữ liệu &amp; báo cáo</h4>
<a href="/export/products.csv">Sản phẩm .csv</a>
<a href="/export/orders.csv">Đơn hàng .csv</a>
<a href="/export/report.txt">Báo cáo .txt</a>
<form method="post" action="/seed" style="margin-top:10px">
<button type="submit">Tạo dữ liệu mẫu</button></form>
</div>
</div>
</main>
</div>
</body></html>
"""

LOGIN = """
<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><title>e_shop - Đăng nhập</title>
""" + STYLE + """
</head><body>
<div class="login-wrap">
<form class="login" method="post" action="/login">
<h2>Đăng nhập</h2>
<p>Tài khoản quản trị mặc định: admin@eshop.local / admin123</p>
{% if error %}<p class="err">{{ error }}</p>{% endif %}
<label>Email</label>
<input name="email" value="admin@eshop.local">
<label>Mật khẩu</label>
<input name="password" type="password">
<button type="submit">Đăng nhập</button>
<p style="margin-top:14px;font-size:13px">e_shop - Python thuần, DAO viết tay, không ORM</p>
</form>
</div>
</body></html>
"""


@app.before_request
def require_login():
    if request.endpoint in ("login", "static"):
        return None
    if not session.get("email"):
        return redirect(url_for("login"))
    return None


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        ok = (email == ADMIN_EMAIL and password == ADMIN_PASSWORD)
        if not ok:
            for user in user_dao.find_all():
                if user.email == email and user.password == password:
                    ok = True
                    break
        if ok:
            session["email"] = email
            return redirect(url_for("dashboard"))
        return render_template_string(LOGIN, error="Sai email hoặc mật khẩu."), 401
    return render_template_string(LOGIN, error=None)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


def render(title, columns, rows, fields, add_url, delete_url, error=None):
    return render_template_string(PAGE, title=title, columns=columns, rows=rows,
                                  fields=fields, add_url=add_url,
                                  delete_url=delete_url,
                                  edit_url=delete_url.replace("/delete", "/edit"),
                                  error=error)


@app.route("/")
def dashboard():
    products = product_dao.find_all()
    categories = category_dao.find_all()
    users = user_dao.find_all()
    orders = order_dao.find_all()
    items = order_item_dao.find_all()
    revenue = sum(i.price * i.quantity for i in items)
    cards = [
        ("Sản phẩm", len(products)),
        ("Danh mục", len(categories)),
        ("Người dùng", len(users)),
        ("Đơn hàng", len(orders)),
        ("Đơn chờ xử lý", sum(1 for o in orders if o.status == "pending")),
        ("Doanh thu đã thu", f"{revenue:,.0f} VND".replace(",", ".")),
    ]
    return render_template_string(
        DASHBOARD, cards=cards,
        low_stock=[f"{p.name}: còn {p.quantity}" for p in products if p.quantity <= 10],
        most_viewed=[f"{p.name}: {p.view} lượt xem"
                     for p in sorted(products, key=lambda p: p.view, reverse=True)[:5]],
        recent_orders=[f"{o.code}: {o.status}" for o in orders[-5:]],
        chart=[(p.name, p.quantity,
                round(p.quantity * 100 / max([x.quantity for x in products] + [1])))
               for p in products],
    )


@app.route("/seed", methods=["POST"])
def seed():
    """Them du lieu mau: 8 dien thoai Trung Quoc, khong them trung ten."""
    categories = category_dao.find_all()
    if not categories:
        category_dao.insert(Category(name="Dien thoai", thumbnail=None))
        categories = category_dao.find_all()
    category = categories[0]
    sample = [
        ("OnePlus 11", "OnePlus 11 16GB/512GB", "15000000", 10),
        ("Huawei Mate 70 Pro", "Huawei Mate 70 Pro 12GB/512GB", "22000000", 8),
        ("Huawei Pura 80 Pro", "Huawei Pura 80 Pro 12GB/512GB", "25000000", 6),
        ("Xiaomi 15 Ultra", "Xiaomi 15 Ultra 16GB/512GB", "30000000", 5),
        ("Honor Magic7 Pro", "Honor Magic7 Pro 12GB/512GB", "24000000", 7),
        ("Vivo X200 Pro", "Vivo X200 Pro 16GB/512GB", "22000000", 9),
        ("OPPO Find X8 Pro", "OPPO Find X8 Pro 16GB/512GB", "23000000", 7),
        ("realme GT7 Pro", "realme GT7 Pro 12GB/256GB", "18000000", 12),
    ]
    existing = {p.name for p in product_dao.find_all()}
    for name, description, price, quantity in sample:
        if name not in existing:
            product_dao.insert(Product(name=name, description=description,
                                       price=Decimal(price), quantity=quantity,
                                       view=0, category_id=category.id))
    flash("Đã tạo dữ liệu mẫu: 8 điện thoại Trung Quốc.")
    return redirect(url_for("dashboard"))


def _csv_response(filename, header, rows):
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(header)
    writer.writerows(rows)
    return Response(buf.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment; filename={filename}"})


@app.route("/export/products.csv")
def export_products():
    rows = [(p.id, p.name, p.description, str(p.price), p.quantity, p.view, p.category_id)
            for p in product_dao.find_all()]
    return _csv_response("products.csv",
                         ["id", "name", "description", "price", "quantity", "view", "category_id"],
                         rows)


@app.route("/export/orders.csv")
def export_orders():
    rows = [(o.id, o.code, o.status, o.user_id, o.created_at)
            for o in order_dao.find_all()]
    return _csv_response("orders.csv",
                         ["id", "code", "status", "user_id", "created_at"], rows)


@app.route("/export/report.txt")
def export_report():
    products = product_dao.find_all()
    orders = order_dao.find_all()
    items = order_item_dao.find_all()
    revenue = sum(i.price * i.quantity for i in items)
    lines = [
        "BAO CAO E-SHOP",
        f"San pham: {len(products)}",
        f"Danh muc: {len(category_dao.find_all())}",
        f"Nguoi dung: {len(user_dao.find_all())}",
        f"Don hang: {len(orders)}",
        f"Doanh thu: {revenue:,.0f} VND".replace(",", "."),
        "",
        "San pham sap het hang:",
    ]
    lines += [f"- {p.name}: con {p.quantity}" for p in products if p.quantity <= 10]
    return Response("\n".join(lines), mimetype="text/plain",
                    headers={"Content-Disposition": "attachment; filename=report.txt"})


@app.route("/products")
def products():
    rows = [(p.id, p.name, p.description, str(p.price), p.quantity, p.category_id)
            for p in product_dao.find_all()]
    return render("Sản phẩm", ["id", "name", "description", "price", "quantity", "category_id"],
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
        return "price, quantity, category_id phải là số.", 400
    flash("Đã lưu thay đổi.")
    return redirect(url_for("products"))


@app.route("/products/delete/<int:row_id>", methods=["POST"])
def delete_product(row_id):
    product_dao.delete(row_id)
    flash("Đã lưu thay đổi.")
    return redirect(url_for("products"))


@app.route("/categories")
def categories():
    rows = [(c.id, c.name, c.thumbnail) for c in category_dao.find_all()]
    return render("Danh mục", ["id", "name", "thumbnail"], rows, ["name"],
                  "/categories/add", "/categories/delete")


@app.route("/categories/add", methods=["POST"])
def add_category():
    category_dao.insert(Category(name=request.form["name"], thumbnail=None))
    flash("Đã lưu thay đổi.")
    return redirect(url_for("categories"))


@app.route("/categories/delete/<int:row_id>", methods=["POST"])
def delete_category(row_id):
    category_dao.delete(row_id)
    flash("Đã lưu thay đổi.")
    return redirect(url_for("categories"))


@app.route("/users")
def users():
    rows = [(u.id, u.email, u.role) for u in user_dao.find_all()]
    return render("Người dùng", ["id", "email", "role"], rows,
                  ["email", "password", "role"], "/users/add", "/users/delete")


@app.route("/users/add", methods=["POST"])
def add_user():
    f = request.form
    user_dao.insert(User(email=f["email"], password=f["password"],
                         role=f["role"] or "customer"))
    flash("Đã lưu thay đổi.")
    return redirect(url_for("users"))


@app.route("/users/delete/<int:row_id>", methods=["POST"])
def delete_user(row_id):
    user_dao.delete(row_id)
    flash("Đã lưu thay đổi.")
    return redirect(url_for("users"))


@app.route("/orders")
def orders():
    rows = [(o.id, o.code, o.status, o.user_id, o.created_at)
            for o in order_dao.find_all()]
    return render("Đơn hàng", ["id", "code", "status", "user_id", "created_at"],
                  rows, ["code", "status", "user_id"],
                  "/orders/add", "/orders/delete")


@app.route("/orders/add", methods=["POST"])
def add_order():
    f = request.form
    try:
        user_id = int(f["user_id"])
    except (ValueError, KeyError):
        return "user_id phải là số.", 400
    order_dao.insert(Order(code=f["code"], status=f["status"] or "pending",
                           user_id=user_id))
    flash("Đã lưu thay đổi.")
    return redirect(url_for("orders"))


@app.route("/orders/delete/<int:row_id>", methods=["POST"])
def delete_order(row_id):
    order_dao.delete(row_id)
    flash("Đã lưu thay đổi.")
    return redirect(url_for("orders"))



EDIT_PAGE = """
<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><title>e_shop - Sửa</title>
""" + STYLE + """
</head><body>
<div class="layout">
""" + SIDEBAR + """
<main>
<h3>{{ title }}</h3>
<form class="add" method="post">
{% for name, value in fields %}
<label style="display:block;margin:8px 0">{{ name }}
<input name="{{ name }}" value="{{ value }}" style="width:320px"></label>
{% endfor %}
<button type="submit">Lưu thay đổi</button>
<a href="{{ back }}" style="margin-left:10px">Quay lại</a>
</form>
</main>
</div>
</body></html>
"""


def edit_form(title, fields, back):
    return render_template_string(EDIT_PAGE, title=title, fields=fields, back=back)


@app.route("/products/edit/<int:row_id>", methods=["GET", "POST"])
def edit_product(row_id):
    product = product_dao.find(row_id)
    if product is None:
        return "Không tìm thấy sản phẩm.", 404
    if request.method == "POST":
        f = request.form
        try:
            product.name = f["name"]
            product.description = f["description"] or None
            product.price = Decimal(f["price"])
            product.quantity = int(f["quantity"])
            product.category_id = int(f["category_id"])
        except (InvalidOperation, ValueError, KeyError):
            return "price, quantity, category_id phải là số.", 400
        product_dao.update(product)
        flash(f"Đã sửa sản phẩm {product.name}.")
        return redirect(url_for("products"))
    return edit_form(f"Sửa sản phẩm #{row_id}",
                     [("name", product.name), ("description", product.description or ""),
                      ("price", str(product.price)), ("quantity", product.quantity),
                      ("category_id", product.category_id)], "/products")


@app.route("/categories/edit/<int:row_id>", methods=["GET", "POST"])
def edit_category(row_id):
    category = category_dao.find(row_id)
    if category is None:
        return "Không tìm thấy danh mục.", 404
    if request.method == "POST":
        category.name = request.form["name"]
        category_dao.update(category)
        flash(f"Đã sửa danh mục {category.name}.")
        return redirect(url_for("categories"))
    return edit_form(f"Sửa danh mục #{row_id}", [("name", category.name)], "/categories")


@app.route("/users/edit/<int:row_id>", methods=["GET", "POST"])
def edit_user(row_id):
    user = user_dao.find(row_id)
    if user is None:
        return "Không tìm thấy người dùng.", 404
    if request.method == "POST":
        f = request.form
        user.email = f["email"]
        if f["password"]:
            user.password = f["password"]
        user.role = f["role"] or "customer"
        user_dao.update(user)
        flash(f"Đã sửa người dùng {user.email}.")
        return redirect(url_for("users"))
    return edit_form(f"Sửa người dùng #{row_id} (mật khẩu để trống = giữ nguyên)",
                     [("email", user.email), ("password", ""), ("role", user.role)], "/users")


@app.route("/orders/edit/<int:row_id>", methods=["GET", "POST"])
def edit_order(row_id):
    order = order_dao.find(row_id)
    if order is None:
        return "Không tìm thấy đơn hàng.", 404
    if request.method == "POST":
        f = request.form
        try:
            order.user_id = int(f["user_id"])
        except (ValueError, KeyError):
            return "user_id phải là số.", 400
        order.code = f["code"]
        order.status = f["status"] or "pending"
        order_dao.update(order)
        flash(f"Đã sửa đơn hàng {order.code}.")
        return redirect(url_for("orders"))
    return edit_form(f"Sửa đơn hàng #{row_id}",
                     [("code", order.code), ("status", order.status),
                      ("user_id", order.user_id)], "/orders")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=True)
