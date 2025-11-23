from ninja import Schema
from typing import Optional, List
from datetime import datetime


class ProductCreate(Schema):
    name: str
    description: Optional[str] = None
    category: Optional[str] = None
    price: float
    stock: int = 0


class ProductUpdate(Schema):
    name: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    price: Optional[float] = None
    stock: Optional[int] = None


class ProductOut(Schema):
    id: int
    owner_id: int
    name: str
    description: Optional[str]
    category: Optional[str]
    price: float
    stock: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class CartItemIn(Schema):
    product_id: int
    quantity: int = 1


class CartItemOut(Schema):
    id: int
    product_id: int
    quantity: int


class OrderItemOut(Schema):
    product_id: int
    quantity: int
    price: float


class OrderOut(Schema):
    id: int
    user_id: int
    status: str
    total: float
    created_at: datetime
    items: List[OrderItemOut]

    class Config:
        orm_mode = True


class OrderStatusUpdate(Schema):
    status: str
