"""Web E-Shop chuyen nghiep (Flask) tren mo hinh DAO da tao.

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
:root{--bg1:#eef2ff;--bg2:#fdf2f8;--bg3:#ecfeff;--ink:#17233b;--muted:#64748b;
--card:rgba(255,255,255,.92);--line:#e2e8f0;--blue:#2563eb;--violet:#7c3aed;
--pink:#db2777;--cyan:#0891b2;--orange:#ea580c;--green:#16a34a;--shadow:0 10px 30px rgba(37,52,110,.12)}
body.dark{--bg1:#0b1020;--bg2:#17102b;--bg3:#06202b;--ink:#e8edf8;--muted:#9aa8c3;
--card:rgba(22,29,50,.94);--line:#2b3858;--shadow:0 10px 30px rgba(0,0,0,.45)}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{font-family:'Segoe UI',system-ui,Arial,sans-serif;margin:0;color:var(--ink);
background:linear-gradient(135deg,var(--bg1),var(--bg2) 55%,var(--bg3));background-attachment:fixed;
transition:background .3s,color .3s}
.layout{display:flex;min-height:100vh}
/* ---------- Sidebar ---------- */
.sidebar{width:236px;flex:none;color:#fff;padding:22px 16px;display:flex;flex-direction:column;gap:6px;
background:linear-gradient(180deg,#1d4ed8,#7c3aed 58%,#db2777);position:sticky;top:0;height:100vh;
box-shadow:4px 0 24px rgba(60,30,140,.25);z-index:20}
.logo{display:flex;align-items:center;gap:11px;margin:2px 6px 2px}
.logo-badge{width:44px;height:44px;border-radius:13px;display:grid;place-items:center;font-size:23px;
background:rgba(255,255,255,.18);border:1px solid rgba(255,255,255,.4);backdrop-filter:blur(4px)}
.logo b{font-size:25px;letter-spacing:.3px}
.sub{opacity:.88;font-size:12.5px;margin:0 6px 20px;line-height:1.55}
.nav-label{font-size:11px;text-transform:uppercase;letter-spacing:1.6px;opacity:.65;margin:8px 12px 4px}
.sidebar a.nav{color:#fff;text-decoration:none;font-weight:600;padding:11px 13px;border-radius:11px;
display:flex;align-items:center;gap:11px;transition:.18s;border:1px solid transparent}
.sidebar a.nav:hover{background:rgba(255,255,255,.16);transform:translateX(3px)}
.sidebar a.nav.active{background:rgba(255,255,255,.24);border-color:rgba(255,255,255,.45);
box-shadow:0 6px 16px rgba(0,0,0,.18)}
.sidebar a.nav .ic{width:22px;text-align:center;font-size:17px}
.spacer{flex:1}
.who{background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.3);border-radius:13px;
padding:11px 13px;font-size:13px;line-height:1.5;word-break:break-all}
.who .role{display:inline-block;background:#fbbf24;color:#713f12;font-weight:700;font-size:11px;
padding:1px 8px;border-radius:999px;margin-top:3px}
.logout{display:block;text-align:center;margin-top:10px;color:#fff;text-decoration:none;font-weight:700;
padding:10px;border-radius:11px;background:rgba(0,0,0,.22);transition:.18s}
.logout:hover{background:rgba(0,0,0,.38)}
/* ---------- Main / topbar ---------- */
main{flex:1;padding:26px 32px 44px;min-width:0;animation:fadeUp .45s ease both}
@keyframes fadeUp{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
.topbar{display:flex;align-items:center;gap:14px;flex-wrap:wrap;margin-bottom:18px}
.topbar h2{margin:0;font-size:27px}
.topbar .hint{color:var(--muted);font-size:13.5px;width:100%;margin:-8px 0 0}
.top-actions{margin-left:auto;display:flex;gap:9px;flex-wrap:wrap}
.btn{display:inline-flex;align-items:center;gap:7px;padding:9px 16px;border-radius:999px;border:0;
cursor:pointer;font-weight:700;font-size:14px;text-decoration:none;color:#fff;
background:linear-gradient(90deg,var(--blue),var(--violet),var(--pink));background-size:160% 100%;
transition:.2s;box-shadow:0 6px 16px rgba(124,58,237,.3)}
.btn:hover{background-position:90% 0;transform:translateY(-2px);box-shadow:0 10px 22px rgba(124,58,237,.38)}
.btn:active{transform:translateY(0) scale(.98)}
.btn.ghost{background:var(--card);color:var(--blue);border:1.5px solid #bcd3f7;box-shadow:none}
body.dark .btn.ghost{color:#93c5fd;border-color:#33507e}
.btn.ghost:hover{background:var(--blue);color:#fff}
.btn.small{padding:6px 13px;font-size:13px}
.btn.danger{background:linear-gradient(90deg,#dc2626,#f97316);box-shadow:0 6px 16px rgba(220,38,38,.3)}
.btn.amber{background:linear-gradient(90deg,#f59e0b,#f97316);box-shadow:0 6px 16px rgba(245,158,11,.32)}
/* ---------- Hero + cards ---------- */
.hero{border-radius:20px;padding:24px 28px;color:#fff;margin-bottom:20px;position:relative;overflow:hidden;
background:linear-gradient(115deg,#1d4ed8,#7c3aed 52%,#db2777 105%);box-shadow:var(--shadow)}
.hero:after{content:"";position:absolute;right:-60px;top:-90px;width:280px;height:280px;border-radius:50%;
background:rgba(255,255,255,.14)}
.hero h2{margin:0 0 6px;font-size:28px;position:relative;z-index:1}
.hero p{margin:0 0 16px;opacity:.92;position:relative;z-index:1}
.hero .row{display:flex;gap:10px;flex-wrap:wrap;position:relative;z-index:1}
.hero .btn{background:rgba(255,255,255,.18);border:1.5px solid rgba(255,255,255,.65);box-shadow:none}
.hero .btn:hover{background:#fff;color:#7c3aed}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(158px,1fr));gap:15px;margin:0 0 20px}
.card{background:var(--card);border-radius:17px;padding:19px 18px 16px;box-shadow:var(--shadow);
text-decoration:none;color:var(--ink);position:relative;overflow:hidden;transition:.2s;border:1px solid var(--line)}
.card:before{content:"";position:absolute;inset:0 0 auto 0;height:6px;background:var(--c,#2563eb)}
.card:hover{transform:translateY(-5px);box-shadow:0 18px 34px rgba(37,52,110,.2)}
.card .ic{font-size:25px}
.card .num{font-size:31px;font-weight:800;color:var(--c,#2563eb);line-height:1.15;margin-top:3px}
.card .lbl{color:var(--muted);font-weight:600;font-size:13.5px}
.card .go{font-size:12px;font-weight:700;color:var(--c,#2563eb);margin-top:7px;display:block}
/* ---------- Boxes / lists / chart ---------- */
.boxes{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:15px}
.box{background:var(--card);border-radius:17px;padding:19px 21px;box-shadow:var(--shadow);border:1px solid var(--line)}
.box h4{margin:0 0 13px;font-size:16.5px;display:flex;align-items:center;gap:8px}
.box ul{margin:0;padding:0;list-style:none}
.box li{display:flex;justify-content:space-between;gap:10px;padding:8px 4px;border-bottom:1px dashed var(--line);
font-size:14.5px}
.box li:last-child{border-bottom:0}
.badge{display:inline-block;padding:2px 10px;border-radius:999px;font-size:12px;font-weight:800;white-space:nowrap}
.badge.low{background:#fee2e2;color:#b91c1c}.badge.ok{background:#dcfce7;color:#166534}
.badge.view{background:#e0e7ff;color:#3730a3}.badge.pend{background:#ffedd5;color:#9a3412}
.badge.done{background:#dcfce7;color:#166534}
.empty{color:var(--muted);text-align:center;padding:14px 0}
.bar-row{display:flex;align-items:center;gap:11px;margin:10px 0;font-size:14px}
.bar-row .name{width:168px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-weight:600}
.bar{flex:1;background:var(--line);border-radius:999px;height:15px;overflow:hidden}
.bar i{display:block;height:100%;width:0;border-radius:999px;transition:width 1s cubic-bezier(.2,.8,.25,1);
background:linear-gradient(90deg,var(--blue),var(--violet),var(--pink))}
.pill-links{display:flex;gap:9px;flex-wrap:wrap;margin-bottom:13px}
.pill-links a{padding:8px 15px;border:1.5px solid #bcd3f7;border-radius:999px;color:var(--blue);
text-decoration:none;font-weight:700;font-size:13.5px;transition:.18s;background:var(--card)}
body.dark .pill-links a{color:#93c5fd;border-color:#33507e}
.pill-links a:hover{background:var(--blue);color:#fff;transform:translateY(-2px)}
/* ---------- Table / forms ---------- */
.toolbar{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:4px 0 13px}
.search-wrap{position:relative;flex:1;min-width:240px;max-width:430px}
.search{width:100%;padding:11px 40px 11px 40px;border:1.5px solid var(--line);border-radius:999px;
background:var(--card);color:var(--ink);font-size:14.5px;outline:none;transition:.18s}
.search:focus{border-color:var(--violet);box-shadow:0 0 0 4px rgba(124,58,237,.16)}
.search-wrap .mag{position:absolute;left:14px;top:50%;transform:translateY(-50%);opacity:.55}
.search-wrap .clear{position:absolute;right:8px;top:50%;transform:translateY(-50%);border:0;cursor:pointer;
width:26px;height:26px;border-radius:50%;background:var(--line);color:var(--ink);font-weight:800;display:none}
.count{color:var(--muted);font-weight:600;font-size:13.5px}
.table-wrap{overflow-x:auto;border-radius:16px;box-shadow:var(--shadow);border:1px solid var(--line)}
table{border-collapse:collapse;background:var(--card);width:100%;min-width:680px}
th{background:linear-gradient(90deg,var(--blue),var(--violet));color:#fff;cursor:pointer;user-select:none;
white-space:nowrap}
th:hover{filter:brightness(1.14)}
th .arrow{font-size:11px;opacity:.85}
th,td{padding:12px 15px;text-align:left;border-bottom:1px solid var(--line);font-size:14.5px}
tbody tr{transition:.14s}
tbody tr:hover td{background:rgba(99,102,241,.09)}
td.price{font-weight:800;color:var(--green);white-space:nowrap}
td .id-chip{background:#e0e7ff;color:#3730a3;font-weight:800;border-radius:8px;padding:2px 9px;font-size:12.5px}
body.dark td .id-chip{background:#26335c;color:#c7d2fe}
.row-actions{white-space:nowrap;display:flex;gap:7px}
form.add{background:var(--card);padding:20px 22px;border-radius:16px;box-shadow:var(--shadow);
border:1px solid var(--line);margin-top:18px;display:none}
form.add.open{display:block;animation:fadeUp .3s ease both}
form.add h4{margin:0 0 13px;font-size:16.5px}
.fields{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:13px;margin-bottom:15px}
.fields label{font-weight:700;font-size:13.5px;color:var(--muted);display:block}
.fields input,.fields select{width:100%;margin-top:5px;padding:10px 12px;border:1.5px solid var(--line);
border-radius:10px;background:var(--card);color:var(--ink);font-size:14.5px;outline:none;transition:.18s}
.fields input:focus,.fields select:focus{border-color:var(--violet);box-shadow:0 0 0 4px rgba(124,58,237,.15)}
/* ---------- Product cards view ---------- */
.grid-view{display:none;grid-template-columns:repeat(auto-fill,minmax(215px,1fr));gap:15px;margin-top:4px}
.grid-view.open{display:grid}
.p-card{background:var(--card);border-radius:17px;padding:19px;box-shadow:var(--shadow);
border:1px solid var(--line);transition:.2s;position:relative;overflow:hidden}
.p-card:before{content:"";position:absolute;inset:0 0 auto 0;height:6px;
background:linear-gradient(90deg,var(--blue),var(--violet),var(--pink))}
.p-card:hover{transform:translateY(-5px)}
.p-card .avatar{width:52px;height:52px;border-radius:15px;display:grid;place-items:center;color:#fff;
font-size:23px;font-weight:800;background:linear-gradient(135deg,var(--blue),var(--pink));margin-bottom:11px}
.p-card b{font-size:16.5px}
.p-card .desc{color:var(--muted);font-size:13px;margin:4px 0 10px;min-height:17px}
.p-card .meta{display:flex;justify-content:space-between;align-items:center;margin-bottom:13px}
/* ---------- Flash / modal / login ---------- */
.flash{background:linear-gradient(90deg,#dcfce7,#bbf7d0);border:1px solid #86efac;color:#166534;
border-radius:13px;padding:13px 17px;margin:0 0 16px;font-weight:700;box-shadow:var(--shadow);
display:flex;justify-content:space-between;gap:12px;animation:fadeUp .3s ease both}
.flash button{border:0;background:none;cursor:pointer;font-weight:900;color:#166534;font-size:15px}
.err{background:#fee2e2;border:1px solid #fca5a5;color:#991b1b;border-radius:13px;padding:12px 16px;font-weight:700}
.modal-bg{display:none;position:fixed;inset:0;background:rgba(10,14,30,.55);z-index:60;
align-items:center;justify-content:center;backdrop-filter:blur(3px)}
.modal-bg.open{display:flex}
.modal{background:var(--card);color:var(--ink);border-radius:19px;padding:27px 29px;width:min(390px,92vw);
box-shadow:0 26px 60px rgba(0,0,0,.35);animation:pop .22s ease both;text-align:center}
@keyframes pop{from{opacity:0;transform:scale(.92)}to{opacity:1;transform:none}}
.modal .big{font-size:44px}
.modal h3{margin:8px 0 6px}
.modal p{color:var(--muted);margin:0 0 19px}
.modal .row{display:flex;gap:10px;justify-content:center}
.login-wrap{display:flex;align-items:center;justify-content:center;min-height:100vh;padding:20px}
.login{background:var(--card);border-radius:22px;padding:36px 38px;width:min(400px,94vw);
box-shadow:0 26px 60px rgba(60,30,140,.28);border:1px solid var(--line);animation:pop .3s ease both}
.login .logo-badge{width:58px;height:58px;font-size:29px;border-radius:17px;color:#fff;margin:0 auto 13px;
background:linear-gradient(135deg,var(--blue),var(--violet),var(--pink))}
.login h2{margin:0 0 5px;text-align:center;font-size:26px}
.login p{color:var(--muted);margin:0 0 18px;text-align:center;font-size:14px}
.login label{display:block;margin:13px 0 5px;font-weight:700;font-size:13.5px}
.login input{width:100%;padding:12px 14px;border:1.5px solid var(--line);border-radius:11px;
background:var(--card);color:var(--ink);font-size:15px;outline:none;transition:.18s}
.login input:focus{border-color:var(--violet);box-shadow:0 0 0 4px rgba(124,58,237,.16)}
.pass-wrap{position:relative}
.pass-wrap button{position:absolute;right:8px;top:50%;transform:translateY(-50%);border:0;cursor:pointer;
background:var(--line);color:var(--ink);border-radius:8px;padding:5px 10px;font-weight:700;font-size:12px}
.login .btn{width:100%;justify-content:center;margin-top:21px;padding:13px;font-size:15.5px}
.demo-box{background:rgba(99,102,241,.1);border:1.5px dashed #a5b4fc;border-radius:12px;padding:11px 14px;
font-size:13.5px;text-align:center;cursor:pointer;transition:.18s}
.demo-box:hover{background:rgba(99,102,241,.2)}
.menu-btn{display:none}
@media(max-width:820px){
 .sidebar{position:fixed;left:-260px;transition:.25s}
 .sidebar.open{left:0}
 .menu-btn{display:inline-flex}
 main{padding:20px 16px 40px}
 .bar-row .name{width:118px}
}
</style>
"""

SCRIPT = """
<script>
// Che do toi / sang, nho lua chon
if(localStorage.getItem('eshop-theme')==='dark')document.body.classList.add('dark');
function doiTheme(){document.body.classList.toggle('dark');
 localStorage.setItem('eshop-theme',document.body.classList.contains('dark')?'dark':'light');
 var b=document.getElementById('themeBtn');if(b)b.textContent=document.body.classList.contains('dark')?'☀️ Sáng':'🌙 Tối';}
document.addEventListener('DOMContentLoaded',function(){
 var b=document.getElementById('themeBtn');
 if(b&&document.body.classList.contains('dark'))b.textContent='☀️ Sáng';
 // So dem chay len o the thong ke
 document.querySelectorAll('[data-count]').forEach(function(el){
  var target=parseFloat(el.dataset.count),t0=null;
  function step(t){if(!t0)t0=t;var p=Math.min((t-t0)/800,1);
   el.textContent=Math.round(target*(1-Math.pow(1-p,3))).toLocaleString('vi-VN');
   if(p<1)requestAnimationFrame(step);}
  requestAnimationFrame(step);});
 // Thanh ton kho chay dan
 setTimeout(function(){document.querySelectorAll('.bar i').forEach(function(i){
  i.style.width=i.dataset.w+'%';});},120);
 // Thong bao tu an sau 4 giay
 document.querySelectorAll('.flash').forEach(function(f){
  setTimeout(function(){f.style.transition='.4s';f.style.opacity='0';
   setTimeout(function(){f.remove();},420);},4200);});
});
function moMenu(){document.querySelector('.sidebar').classList.toggle('open');}
function locBang(){
 var q=document.getElementById('search').value.toLowerCase(),n=0;
 document.querySelector('.search-wrap .clear').style.display=q?'block':'none';
 document.querySelectorAll('tbody tr').forEach(function(tr){
  var show=tr.textContent.toLowerCase().includes(q);
  tr.style.display=show?'':'none';if(show)n++;});
 document.querySelectorAll('.p-card').forEach(function(c){
  c.style.display=c.textContent.toLowerCase().includes(q)?'':'none';});
 var c=document.getElementById('rowCount');
 if(c)c.textContent='Đang hiện '+n+' dòng';
 var e=document.getElementById('noResult');
 if(e)e.style.display=n?'none':'block';
}
function xoaTim(){var s=document.getElementById('search');s.value='';locBang();s.focus();}
var sortState={};
function sapXep(col,th){
 var tbody=document.querySelector('tbody');if(!tbody)return;
 var rows=Array.from(tbody.querySelectorAll('tr'));
 var dir=sortState[col]==='asc'?'desc':'asc';sortState={};sortState[col]=dir;
 document.querySelectorAll('th .arrow').forEach(function(a){a.textContent=' ⇅';});
 th.querySelector('.arrow').textContent=dir==='asc'?' ▲':' ▼';
 rows.sort(function(a,b){
  var x=a.children[col].textContent.trim(),y=b.children[col].textContent.trim();
  var nx=parseFloat(x.replace(/[^0-9.-]/g,'')),ny=parseFloat(y.replace(/[^0-9.-]/g,''));
  var cmp=(!isNaN(nx)&&!isNaN(ny)&&/^[0-9.,\\s]+$/.test(x)&&/^[0-9.,\\s]+$/.test(y))
    ?nx-ny:x.localeCompare(y,'vi');
  return dir==='asc'?cmp:-cmp;});
 rows.forEach(function(r){tbody.appendChild(r);});
}
function moFormThem(){var f=document.getElementById('addForm');
 f.classList.toggle('open');
 if(f.classList.contains('open')){f.scrollIntoView({behavior:'smooth',block:'center'});
  var i=f.querySelector('input');if(i)i.focus();}}
function doiKieuXem(btn){
 var grid=document.getElementById('gridView'),wrap=document.getElementById('tableWrap');
 if(!grid)return;
 var open=grid.classList.toggle('open');
 wrap.style.display=open?'none':'';
 btn.textContent=open?'☰ Xem dạng bảng':'▦ Xem dạng thẻ';
}
var deleteForm=null;
function hoiXoa(form,label){
 deleteForm=form;
 document.getElementById('delLabel').textContent=label;
 document.getElementById('modalBg').classList.add('open');
 return false;
}
function dongModal(){document.getElementById('modalBg').classList.remove('open');deleteForm=null;}
function xacNhanXoa(){if(deleteForm)deleteForm.submit();}
document.addEventListener('keydown',function(e){if(e.key==='Escape')dongModal();});
</script>
"""

NAV = [("/", "⌂", "Tổng quan"), ("/products", "▦", "Sản phẩm"),
       ("/categories", "☰", "Danh mục"), ("/users", "◉", "Người dùng"),
       ("/orders", "✎", "Đơn hàng")]


def sidebar():
    is_admin = session.get("role") == "admin"
    links = "".join(
        f'<a class="nav{" active" if request.path == url else ""}" href="{url}">'
        f'<span class="ic">{icon}</span>{label}</a>'
        for url, icon, label in NAV if is_admin or url != "/users")
    return f"""
<div class="sidebar">
 <div class="logo"><div class="logo-badge">🛒</div><b>e_shop</b></div>
 <p class="sub">Quản lý bán hàng<br>DAO viết tay, không ORM</p>
 <div class="nav-label">Menu chính</div>
 {links}
 <div class="spacer"></div>
 <div class="who">👤 {session.get('email', '')}<br>
 <span class="role">{'👑 ADMIN - quyền cao nhất' if session.get('role') == 'admin' else '🙂 Người dùng'}</span></div>
 <a class="logout" href="/logout">⏻ Đăng xuất</a>
</div>"""


MODAL = """
<div class="modal-bg" id="modalBg" onclick="if(event.target===this)dongModal()">
 <div class="modal">
  <div class="big">🗑️</div>
  <h3>Xóa thật không?</h3>
  <p>Bạn sắp xóa <b id="delLabel"></b>.<br>Thao tác này không hoàn tác được.</p>
  <div class="row">
   <button class="btn ghost" onclick="dongModal()">Hủy bỏ</button>
   <button class="btn danger" onclick="xacNhanXoa()">Xóa luôn</button>
  </div>
 </div>
</div>
"""

FLASH = """{% for msg in get_flashed_messages() %}
<p class="flash"><span>✅ {{ msg }}</span>
<button onclick="this.parentElement.remove()" title="Đóng">✕</button></p>{% endfor %}
{% if error %}<p class="err">⚠️ {{ error }}</p>{% endif %}"""

TOP_ACTIONS = """
<div class="top-actions">
 <button class="btn ghost menu-btn" onclick="moMenu()">☰ Menu</button>
 <button class="btn ghost" id="themeBtn" onclick="doiTheme()">🌙 Tối</button>
 <button class="btn ghost" onclick="location.reload()">↻ Làm mới</button>
</div>"""

PAGE = """
<!doctype html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>e_shop - {{ title }}</title>
""" + STYLE + """
</head><body>
<div class="layout">
{{ sidebar|safe }}
<main>
""" + FLASH + """
<div class="topbar"><h2>{{ icon }} {{ title }}</h2>
""" + TOP_ACTIONS + """
<p class="hint">{{ hint }}</p></div>
<div class="toolbar">
 <div class="search-wrap"><span class="mag">🔍</span>
 <input class="search" id="search" placeholder="Tìm kiếm trong bảng..." onkeyup="locBang()">
 <button class="clear" onclick="xoaTim()" title="Xóa tìm kiếm">✕</button></div>
 <span class="count" id="rowCount">Đang hiện {{ rows|length }} dòng</span>
 {% if grid %}<button class="btn ghost small" onclick="doiKieuXem(this)">▦ Xem dạng thẻ</button>{% endif %}
 {% if is_admin %}<button class="btn small" onclick="moFormThem()">＋ Thêm mới</button>{% endif %}
</div>
<div class="table-wrap" id="tableWrap">
<table><thead><tr>
{% for c in columns %}<th onclick="sapXep({{ loop.index0 }},this)">{{ c }}<span class="arrow"> ⇅</span></th>{% endfor %}
{% if is_admin %}<th>Thao tác</th>{% endif %}</tr></thead>
<tbody>
{% for row in rows %}
<tr>{% for cell in row %}
{% if loop.first %}<td><span class="id-chip">#{{ cell }}</span></td>
{% elif columns[loop.index0] == 'price' %}<td class="price">{{ cell }}</td>
{% else %}<td>{{ cell }}</td>{% endif %}{% endfor %}
{% if is_admin %}<td><div class="row-actions">
<a class="btn amber small" href="{{ edit_url }}/{{ row[0] }}">✎ Sửa</a>
<form method="post" action="{{ delete_url }}/{{ row[0] }}"
 onsubmit="return hoiXoa(this,'dòng #{{ row[0] }}')">
<button class="btn danger small" type="submit">🗑 Xóa</button></form>
</div></td>{% endif %}</tr>
{% endfor %}
</tbody></table>
<p class="empty" id="noResult" style="display:none">Không tìm thấy dòng nào khớp. 🔎</p>
{% if not rows %}<p class="empty">Chưa có dữ liệu. Bấm <b>＋ Thêm mới</b> hoặc về Tổng quan bấm <b>Tạo dữ liệu mẫu</b>.</p>{% endif %}
</div>
{% if grid %}
<div class="grid-view" id="gridView">
{% for row in rows %}
<div class="p-card">
 <div class="avatar">{{ row[1][0]|upper }}</div>
 <b>{{ row[1] }}</b>
 <div class="desc">{{ row[2] or '' }}</div>
 <div class="meta"><span class="price" style="font-weight:800;color:var(--green)">{{ row[3] }}</span>
 <span class="badge {{ 'low' if row[4] <= 5 else 'ok' }}">Còn {{ row[4] }}</span></div>
 {% if is_admin %}<div class="row-actions">
 <a class="btn amber small" href="{{ edit_url }}/{{ row[0] }}">✎ Sửa</a>
 <form method="post" action="{{ delete_url }}/{{ row[0] }}"
  onsubmit="return hoiXoa(this,'{{ row[1] }}')">
 <button class="btn danger small" type="submit">🗑 Xóa</button></form>
 </div>{% endif %}
</div>
{% endfor %}
</div>
{% endif %}
{% if is_admin %}<form class="add" id="addForm" method="post" action="{{ add_url }}">
<h4>＋ Thêm {{ title|lower }} mới</h4>
<div class="fields">
{% for f in fields %}<label>{{ f }}
{% if f in options %}<select name="{{ f }}">
{% for val, label in options[f] %}<option value="{{ val }}">{{ label }}</option>{% endfor %}
</select>{% else %}<input name="{{ f }}" placeholder="Nhập {{ f }}...">{% endif %}
</label>{% endfor %}
</div>
<button class="btn" type="submit">✔ Lưu vào database</button>
<button class="btn ghost" type="button" onclick="moFormThem()">Đóng</button>
</form>{% endif %}
</main>
</div>
""" + MODAL + SCRIPT + """
</body></html>
"""

DASHBOARD = """
<!doctype html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>e_shop - Tổng quan</title>
""" + STYLE + """
</head><body>
<div class="layout">
{{ sidebar|safe }}
<main>
""" + FLASH + """
<div class="topbar"><h2>⌂ Tổng quan quản trị</h2>
""" + TOP_ACTIONS + """
<p class="hint">Toàn bộ số liệu lấy trực tiếp từ database qua DAO. Bấm vào thẻ để đi tới trang tương ứng.</p></div>
<div class="hero">
 <h2>Xin chào, {{ '👑 ADMIN' if is_admin else 'bạn' }} 👋</h2>
 <p>Đây là trung tâm điều khiển e_shop: sản phẩm, đơn hàng, doanh thu và báo cáo, tất cả trong một nơi.</p>
 <div class="row">
  <a class="btn" href="/products">▦ Quản lý sản phẩm</a>
  <a class="btn" href="/orders">✎ Xem đơn hàng</a>
  {% if is_admin %}<form method="post" action="/seed" style="display:inline">
  <button class="btn" type="submit">✨ Tạo dữ liệu mẫu</button></form>{% endif %}
 </div>
</div>
<div class="cards">
{% for lbl, num, icon, color, link, is_money in cards %}
<a class="card" href="{{ link }}" style="--c:{{ color }}">
 <div class="ic">{{ icon }}</div>
 {% if is_money %}<div class="num">{{ num }}</div>
 {% else %}<div class="num" data-count="{{ num }}">0</div>{% endif %}
 <div class="lbl">{{ lbl }}</div><span class="go">Xem chi tiết →</span>
</a>
{% endfor %}
</div>
<div class="boxes">
<div class="box"><h4>⚠️ Sản phẩm sắp hết hàng</h4><ul>
{% for name, qty in low_stock %}
<li><span>{{ name }}</span><span class="badge {{ 'low' if qty <= 5 else 'ok' }}">Còn {{ qty }}</span></li>
{% else %}<li class="empty">Chưa có sản phẩm nào</li>{% endfor %}
</ul></div>
<div class="box"><h4>🔥 Sản phẩm xem nhiều nhất</h4><ul>
{% for name, view in most_viewed %}
<li><span>{{ name }}</span><span class="badge view">{{ view }} lượt xem</span></li>
{% else %}<li class="empty">Chưa có sản phẩm nào</li>{% endfor %}
</ul></div>
<div class="box"><h4>🧾 Đơn hàng gần đây</h4><ul>
{% for code, status in recent_orders %}
<li><span>{{ code }}</span><span class="badge {{ 'pend' if status == 'pending' else 'done' }}">{{ status }}</span></li>
{% else %}<li class="empty">Chưa có đơn hàng nào</li>{% endfor %}
</ul></div>
<div class="box"><h4>📦 Tồn kho theo sản phẩm</h4>
{% for name, qty, pct in chart %}
<div class="bar-row"><span class="name" title="{{ name }}">{{ name }}</span>
<span class="bar"><i data-w="{{ pct }}"></i></span><b>{{ qty }}</b></div>
{% else %}<p class="empty">Chưa có sản phẩm nào</p>{% endfor %}
</div>
{% if is_admin %}<div class="box"><h4>⬇ Dữ liệu &amp; báo cáo</h4>
<div class="pill-links">
<a href="/export/products.csv">⬇ Sản phẩm .csv</a>
<a href="/export/orders.csv">⬇ Đơn hàng .csv</a>
<a href="/export/report.txt">⬇ Báo cáo .txt</a>
</div>
<form method="post" action="/seed">
<button class="btn" type="submit">✨ Tạo dữ liệu mẫu (8 điện thoại Trung Quốc)</button></form>
<p style="color:var(--muted);font-size:13px;margin:12px 0 0">
Bấm nhiều lần không bị trùng, máy tự bỏ qua sản phẩm đã có.</p>
</div>{% endif %}
{% if is_admin %}<div class="box"><h4>⚡ Thao tác nhanh</h4>
<div class="pill-links">
<a href="/products">＋ Thêm sản phẩm</a>
<a href="/categories">＋ Thêm danh mục</a>
<a href="/users">＋ Thêm người dùng</a>
<a href="/orders">＋ Thêm đơn hàng</a>
<a href="/logout">⏻ Đăng xuất</a>
</div>
<p style="color:var(--muted);font-size:13px;margin:4px 0 0">
Mọi nút thêm / sửa / xóa đều gọi DAO viết tay (insert, update, delete), không dùng ORM.</p>
</div>{% else %}<div class="box"><h4>🙂 Tài khoản người dùng</h4>
<p style="color:var(--muted);margin:0;line-height:1.7">Bạn xem được sản phẩm, danh mục và
đơn hàng của chính mình. Thêm / sửa / xóa dữ liệu là quyền của
<b>👑 ADMIN</b>, giống root trong Kali Linux.</p></div>{% endif %}
</div>
</main>
</div>
""" + MODAL + SCRIPT + """
</body></html>
"""

LOGIN = """
<!doctype html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>e_shop - Đăng nhập</title>
""" + STYLE + """
</head><body>
<div class="login-wrap">
<form class="login" method="post" action="/login">
<div class="logo-badge">🛒</div>
<h2>Đăng nhập e_shop</h2>
<p>Hệ thống quản lý bán hàng, DAO viết tay, không ORM</p>
{% if error %}<p class="err">⚠️ {{ error }}</p>{% endif %}
<div class="demo-box" onclick="dienSan()" title="Bấm để điền sẵn">
👉 Bấm vào đây để điền sẵn tài khoản quản trị<br>
<b>admin@eshop.local / admin123</b></div>
<label>Email</label>
<input id="email" name="email" value="admin@eshop.local" autocomplete="username">
<label>Mật khẩu</label>
<div class="pass-wrap">
<input id="password" name="password" type="password" autocomplete="current-password"
 placeholder="Nhập mật khẩu...">
<button type="button" onclick="hienMatKhau(this)">Hiện</button>
</div>
<button class="btn" type="submit">Đăng nhập →</button>
<p style="margin-top:16px">Chưa có tài khoản?
<a href="/register" style="color:#7c3aed;font-weight:800">Đăng ký ngay</a></p>
<p style="font-size:12.5px;margin-top:4px">👑 ADMIN: toàn quyền quản lý &nbsp;•&nbsp;
🙂 Người dùng: xem sản phẩm và đơn của mình</p>
<p style="margin-top:16px;font-size:12.5px">e_shop - Python thuần, Flask + DAO viết tay</p>
</form>
</div>
<script>
if(localStorage.getItem('eshop-theme')==='dark')document.body.classList.add('dark');
function dienSan(){document.getElementById('email').value='admin@eshop.local';
 var p=document.getElementById('password');p.value='admin123';p.focus();}
function hienMatKhau(btn){var p=document.getElementById('password');
 var show=p.type==='password';p.type=show?'text':'password';
 btn.textContent=show?'Ẩn':'Hiện';}
</script>
</body></html>
"""


REGISTER = """
<!doctype html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>e_shop - Đăng ký</title>
""" + STYLE + """
</head><body>
<div class="login-wrap">
<form class="login" method="post" action="/register" onsubmit="return kiemTra()">
<div class="logo-badge">✨</div>
<h2>Đăng ký tài khoản</h2>
<p>Tạo tài khoản người dùng để xem sản phẩm và đơn hàng của bạn</p>
{% if error %}<p class="err">⚠️ {{ error }}</p>{% endif %}
<label>Email</label>
<input id="email" name="email" type="email" placeholder="vd: ten@eshop.local"
 value="{{ email or '' }}" autocomplete="username" required>
<label>Mật khẩu (ít nhất 6 ký tự)</label>
<div class="pass-wrap">
<input id="password" name="password" type="password" autocomplete="new-password"
 placeholder="Nhập mật khẩu..." required>
<button type="button" onclick="hienMatKhau('password',this)">Hiện</button>
</div>
<div style="height:7px;border-radius:99px;background:var(--line);margin-top:9px;overflow:hidden">
<i id="strength" style="display:block;height:100%;width:0;border-radius:99px;transition:.3s;
background:linear-gradient(90deg,#dc2626,#f59e0b,#16a34a)"></i></div>
<p id="strengthText" style="text-align:left;font-size:12.5px;margin:5px 0 0"></p>
<label>Xác nhận mật khẩu</label>
<div class="pass-wrap">
<input id="confirm" name="confirm" type="password" autocomplete="new-password"
 placeholder="Nhập lại mật khẩu..." required>
<button type="button" onclick="hienMatKhau('confirm',this)">Hiện</button>
</div>
<p id="matchText" style="text-align:left;font-size:12.5px;margin:6px 0 0;font-weight:700"></p>
<button class="btn" type="submit">Tạo tài khoản 🎉</button>
<p style="margin-top:16px">Đã có tài khoản?
<a href="/login" style="color:#7c3aed;font-weight:800">Đăng nhập</a></p>
<p style="font-size:12.5px;margin-top:4px">Tài khoản đăng ký là 🙂 Người dùng.
👑 ADMIN do quản trị cấp quyền trong trang Người dùng.</p>
</form>
</div>
<script>
if(localStorage.getItem('eshop-theme')==='dark')document.body.classList.add('dark');
function hienMatKhau(id,btn){var p=document.getElementById(id);
 var show=p.type==='password';p.type=show?'text':'password';
 btn.textContent=show?'Ẩn':'Hiện';}
var pw=document.getElementById('password'),cf=document.getElementById('confirm');
function capNhat(){
 var v=pw.value,score=0;
 if(v.length>=6)score++;if(v.length>=10)score++;
 if(/[0-9]/.test(v))score++;if(/[A-Z]/.test(v)||/[^A-Za-z0-9]/.test(v))score++;
 document.getElementById('strength').style.width=(score*25)+'%';
 document.getElementById('strengthText').textContent=
  !v?'':['Rất yếu 😬','Yếu','Trung bình','Khá mạnh 💪','Rất mạnh 🔥'][score];
 var m=document.getElementById('matchText');
 if(!cf.value){m.textContent='';}
 else if(cf.value===v){m.textContent='✅ Hai mật khẩu khớp nhau';m.style.color='#16a34a';}
 else{m.textContent='❌ Hai mật khẩu chưa khớp';m.style.color='#dc2626';}
}
pw.addEventListener('input',capNhat);cf.addEventListener('input',capNhat);
function kiemTra(){
 if(pw.value.length<6){alert('Mật khẩu phải ít nhất 6 ký tự.');return false;}
 if(pw.value!==cf.value){alert('Xác nhận mật khẩu chưa khớp.');cf.focus();return false;}
 return true;
}
</script>
</body></html>
"""

EDIT_PAGE = """
<!doctype html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>e_shop - {{ title }}</title>
""" + STYLE + """
</head><body>
<div class="layout">
{{ sidebar|safe }}
<main>
<div class="topbar"><h2>✎ {{ title }}</h2>
""" + TOP_ACTIONS + """
<p class="hint">Sửa xong bấm Lưu, dữ liệu được ghi xuống database qua DAO update().</p></div>
<form class="add open" method="post" style="max-width:640px">
<div class="fields" style="grid-template-columns:1fr">
{% for name, value in fields %}
<label>{{ name }}<input name="{{ name }}" value="{{ value }}"></label>
{% endfor %}
</div>
<button class="btn" type="submit">✔ Lưu thay đổi</button>
<a class="btn ghost" href="{{ back }}">← Quay lại</a>
</form>
</main>
</div>
""" + MODAL + SCRIPT + """
</body></html>
"""


@app.errorhandler(Exception)
def handle_db_error(e):
    """Loi database (khoa ngoai, trung du lieu...) hien thong bao de hieu."""
    from werkzeug.exceptions import HTTPException
    if isinstance(e, HTTPException):
        return e
    msg = str(e)
    if "foreign key" in msg:
        friendly = ("Không lưu được: dữ liệu liên kết không tồn tại. "
                    "Ví dụ đơn hàng phải thuộc về một người dùng đã có, "
                    "sản phẩm phải thuộc danh mục đã có. "
                    "Hãy thêm người dùng/danh mục trước, rồi chọn trong ô thả xuống.")
    elif "Duplicate" in msg:
        friendly = "Không lưu được: dữ liệu này đã tồn tại (bị trùng)."
    else:
        friendly = f"Không lưu được, database báo lỗi: {msg}"
    flash(friendly)
    return redirect(request.referrer or url_for("dashboard"))


def is_admin():
    return session.get("role") == "admin"


def admin_only():
    """Chi ADMIN (quyen cao nhat, nhu root) moi duoc sua du lieu."""
    if is_admin():
        return None
    flash("⛔ Chỉ 👑 ADMIN mới có quyền này. Tài khoản người dùng chỉ xem được.")
    return redirect(request.referrer or url_for("dashboard"))


def money(value):
    return f"{value:,.0f} VND".replace(",", ".")


@app.before_request
def require_login():
    if request.endpoint in ("login", "register", "static"):
        return None
    if not session.get("email"):
        return redirect(url_for("login"))
    return None


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        if email == ADMIN_EMAIL and password == ADMIN_PASSWORD:
            session.update(email=email, role="admin", user_id=None)
            flash("Xin chào 👑 ADMIN, bạn có toàn quyền quản lý hệ thống.")
            return redirect(url_for("dashboard"))
        for user in user_dao.find_all():
            if user.email == email and user.password == password:
                session.update(email=email, role=user.role or "customer",
                               user_id=user.id)
                flash(f"Xin chào {email}, đăng nhập thành công.")
                return redirect(url_for("dashboard"))
        return render_template_string(LOGIN, error="Sai email hoặc mật khẩu."), 401
    return render_template_string(LOGIN, error=None)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm", "")
        error = None
        if "@" not in email or "." not in email:
            error = "Email chưa đúng định dạng."
        elif len(password) < 6:
            error = "Mật khẩu phải ít nhất 6 ký tự."
        elif password != confirm:
            error = "Xác nhận mật khẩu chưa khớp."
        elif email == ADMIN_EMAIL or any(u.email == email for u in user_dao.find_all()):
            error = "Email này đã có tài khoản, hãy đăng nhập."
        if error:
            return render_template_string(REGISTER, error=error, email=email), 400
        user_id = user_dao.insert(User(email=email, password=password,
                                       role="customer"))
        session.update(email=email, role="customer", user_id=user_id)
        flash(f"🎉 Đăng ký thành công, chào mừng {email}!")
        return redirect(url_for("dashboard"))
    return render_template_string(REGISTER, error=None, email="")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


def render(title, icon, hint, columns, rows, fields, add_url, delete_url,
           grid=False, error=None, options=None):
    return render_template_string(
        PAGE, title=title, icon=icon, hint=hint, columns=columns, rows=rows,
        fields=fields, add_url=add_url, delete_url=delete_url,
        edit_url=delete_url.replace("/delete", "/edit"),
        grid=grid, sidebar=sidebar(), error=error, options=options or {},
        is_admin=is_admin())


@app.route("/")
def dashboard():
    products = product_dao.find_all()
    categories = category_dao.find_all()
    users = user_dao.find_all()
    orders = order_dao.find_all()
    items = order_item_dao.find_all()
    revenue = sum(i.price * i.quantity for i in items)
    cards = [
        ("Sản phẩm", len(products), "▦", "#2563eb", "/products", False),
        ("Danh mục", len(categories), "☰", "#0891b2", "/categories", False),
        ("Người dùng", len(users), "◉", "#7c3aed", "/users", False),
        ("Đơn hàng", len(orders), "✎", "#db2777", "/orders", False),
        ("Đơn chờ xử lý", sum(1 for o in orders if o.status == "pending"),
         "⏳", "#ea580c", "/orders", False),
        ("Doanh thu đã thu", money(revenue), "💰", "#16a34a", "/orders", True),
    ]
    return render_template_string(
        DASHBOARD, cards=cards, sidebar=sidebar(), error=None, is_admin=is_admin(),
        low_stock=[(p.name, p.quantity) for p in products if p.quantity <= 10],
        most_viewed=[(p.name, p.view)
                     for p in sorted(products, key=lambda p: p.view, reverse=True)[:5]],
        recent_orders=[(o.code, o.status) for o in orders[-5:]],
        chart=[(p.name, p.quantity,
                round(p.quantity * 100 / max([x.quantity for x in products] + [1])))
               for p in products],
    )


@app.route("/seed", methods=["POST"])
def seed():
    guard = admin_only()
    if guard:
        return guard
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
    added = 0
    for name, description, price, quantity in sample:
        if name not in existing:
            product_dao.insert(Product(name=name, description=description,
                                       price=Decimal(price), quantity=quantity,
                                       view=0, category_id=category.id))
            added += 1
    if not user_dao.find_all():
        user_dao.insert(User(email="khach@eshop.local", password="123456",
                             role="customer"))
    if not order_dao.find_all():
        demo_user = user_dao.find_all()[0]
        order_id = order_dao.insert(Order(code="ORD001", status="pending",
                                          user_id=demo_user.id))
        oneplus = next((x for x in product_dao.find_all()
                        if x.name == "OnePlus 11"), None)
        if oneplus is not None and order_id:
            from models import OrderItem
            order_item_dao.insert(OrderItem(quantity=1, price=oneplus.price,
                                            order_id=order_id,
                                            product_id=oneplus.id))
    if added:
        flash(f"Đã tạo dữ liệu mẫu: thêm {added} điện thoại Trung Quốc.")
    else:
        flash("Dữ liệu mẫu đã có đủ 8 điện thoại, không thêm trùng.")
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
    guard = admin_only()
    if guard:
        return guard
    rows = [(p.id, p.name, p.description, str(p.price), p.quantity, p.view, p.category_id)
            for p in product_dao.find_all()]
    return _csv_response("products.csv",
                         ["id", "name", "description", "price", "quantity", "view", "category_id"],
                         rows)


@app.route("/export/orders.csv")
def export_orders():
    guard = admin_only()
    if guard:
        return guard
    rows = [(o.id, o.code, o.status, o.user_id, o.created_at)
            for o in order_dao.find_all()]
    return _csv_response("orders.csv",
                         ["id", "code", "status", "user_id", "created_at"], rows)


@app.route("/export/report.txt")
def export_report():
    guard = admin_only()
    if guard:
        return guard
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
        f"Doanh thu: {money(revenue)}",
        "",
        "San pham sap het hang:",
    ]
    lines += [f"- {p.name}: con {p.quantity}" for p in products if p.quantity <= 10]
    return Response("\n".join(lines), mimetype="text/plain",
                    headers={"Content-Disposition": "attachment; filename=report.txt"})


@app.route("/products")
def products():
    rows = [(p.id, p.name, p.description, money(p.price), p.quantity, p.category_id)
            for p in product_dao.find_all()]
    return render("Sản phẩm", "▦",
                  "Tìm kiếm, sắp xếp bằng cách bấm tiêu đề cột, hoặc chuyển sang xem dạng thẻ.",
                  ["id", "name", "description", "price", "quantity", "category_id"],
                  rows, ["name", "description", "price", "quantity", "category_id"],
                  "/products/add", "/products/delete", grid=True,
                  options={"category_id": [(c.id, f"#{c.id} {c.name}") for c in category_dao.find_all()]})


@app.route("/products/add", methods=["POST"])
def add_product():
    guard = admin_only()
    if guard:
        return guard
    f = request.form
    try:
        product_dao.insert(Product(
            name=f["name"], description=f["description"] or None,
            price=Decimal(f["price"]), quantity=int(f["quantity"]),
            view=0, category_id=int(f["category_id"])))
    except (InvalidOperation, ValueError, KeyError):
        return "price, quantity, category_id phải là số.", 400
    flash(f"Đã thêm sản phẩm {f['name']}.")
    return redirect(url_for("products"))


@app.route("/products/delete/<int:row_id>", methods=["POST"])
def delete_product(row_id):
    guard = admin_only()
    if guard:
        return guard
    product_dao.delete(row_id)
    flash(f"Đã xóa sản phẩm #{row_id}.")
    return redirect(url_for("products"))


@app.route("/categories")
def categories():
    rows = [(c.id, c.name, c.thumbnail) for c in category_dao.find_all()]
    return render("Danh mục", "☰", "Nhóm sản phẩm theo danh mục, ví dụ Điện thoại.",
                  ["id", "name", "thumbnail"], rows, ["name"],
                  "/categories/add", "/categories/delete")


@app.route("/categories/add", methods=["POST"])
def add_category():
    guard = admin_only()
    if guard:
        return guard
    category_dao.insert(Category(name=request.form["name"], thumbnail=None))
    flash(f"Đã thêm danh mục {request.form['name']}.")
    return redirect(url_for("categories"))


@app.route("/categories/delete/<int:row_id>", methods=["POST"])
def delete_category(row_id):
    guard = admin_only()
    if guard:
        return guard
    category_dao.delete(row_id)
    flash(f"Đã xóa danh mục #{row_id}.")
    return redirect(url_for("categories"))


@app.route("/users")
def users():
    guard = admin_only()
    if guard:
        return guard
    rows = [(u.id, u.email, u.role) for u in user_dao.find_all()]
    return render("Người dùng", "◉", "Tài khoản đăng nhập hệ thống và vai trò của họ.",
                  ["id", "email", "role"], rows,
                  ["email", "password", "role"], "/users/add", "/users/delete",
                  options={"role": [("customer", "customer (khách)"), ("admin", "admin (quản trị)")]})


@app.route("/users/add", methods=["POST"])
def add_user():
    guard = admin_only()
    if guard:
        return guard
    f = request.form
    user_dao.insert(User(email=f["email"], password=f["password"],
                         role=f["role"] or "customer"))
    flash(f"Đã thêm người dùng {f['email']}.")
    return redirect(url_for("users"))


@app.route("/users/delete/<int:row_id>", methods=["POST"])
def delete_user(row_id):
    guard = admin_only()
    if guard:
        return guard
    user_dao.delete(row_id)
    flash(f"Đã xóa người dùng #{row_id}.")
    return redirect(url_for("users"))


@app.route("/orders")
def orders():
    all_orders = order_dao.find_all()
    if not is_admin():
        all_orders = [o for o in all_orders if o.user_id == session.get("user_id")]
    rows = [(o.id, o.code, o.status, o.user_id, o.created_at) for o in all_orders]
    return render("Đơn hàng", "✎", "Đơn của khách, trạng thái pending là đang chờ xử lý." if is_admin() else "Đây là đơn hàng của chính bạn.",
                  ["id", "code", "status", "user_id", "created_at"],
                  rows, ["code", "status", "user_id"],
                  "/orders/add", "/orders/delete",
                  options={"status": [("pending", "pending (chờ xử lý)"), ("paid", "paid (đã thanh toán)"), ("shipped", "shipped (đã giao)"), ("cancelled", "cancelled (đã hủy)")],
                           "user_id": [(u.id, f"#{u.id} {u.email}") for u in user_dao.find_all()]})


@app.route("/orders/add", methods=["POST"])
def add_order():
    guard = admin_only()
    if guard:
        return guard
    f = request.form
    try:
        user_id = int(f["user_id"])
    except (ValueError, KeyError):
        return "user_id phải là số.", 400
    order_dao.insert(Order(code=f["code"], status=f["status"] or "pending",
                           user_id=user_id))
    flash(f"Đã thêm đơn hàng {f['code']}.")
    return redirect(url_for("orders"))


@app.route("/orders/delete/<int:row_id>", methods=["POST"])
def delete_order(row_id):
    guard = admin_only()
    if guard:
        return guard
    order_dao.delete(row_id)
    flash(f"Đã xóa đơn hàng #{row_id}.")
    return redirect(url_for("orders"))


def edit_form(title, fields, back):
    return render_template_string(EDIT_PAGE, title=title, fields=fields,
                                  back=back, sidebar=sidebar(), error=None)


@app.route("/products/edit/<int:row_id>", methods=["GET", "POST"])
def edit_product(row_id):
    guard = admin_only()
    if guard:
        return guard
    product = product_dao.find(row_id)
    if product is None:
        return "Không tìm thấy sản phẩm.", 404
    if request.method == "POST":
        f = request.form
        try:
            product.name = f["name"]
            product.description = f["description"] or None
            product.price = Decimal(f["price"].replace(".", "").replace(" VND", ""))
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
    guard = admin_only()
    if guard:
        return guard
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
    guard = admin_only()
    if guard:
        return guard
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
    guard = admin_only()
    if guard:
        return guard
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
