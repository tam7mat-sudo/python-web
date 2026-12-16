from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Optional


@dataclass
class User:
    id: Optional[int] = None
    email: str = ""
    password: str = ""
    role: str = "customer"


@dataclass
class Category:
    id: Optional[int] = None
    name: str = ""
    thumbnail: Optional[str] = None


@dataclass
class Product:
    id: Optional[int] = None
    name: str = ""
    description: Optional[str] = None
    price: Decimal = Decimal("0")
    quantity: int = 0
    view: int = 0
    category_id: int = 0
    created_at: Optional[datetime] = None


@dataclass
class Order:
    id: Optional[int] = None
    code: Optional[str] = None
    status: str = "pending"
    user_id: int = 0
    created_at: Optional[datetime] = None


@dataclass
class OrderItem:
    id: Optional[int] = None
    quantity: int = 0
    price: Decimal = Decimal("0")
    order_id: int = 0
    product_id: int = 0
