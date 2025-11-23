from ninja import Router
from ninja.params import Header, Query
from typing import List, Optional, Any
from django.shortcuts import get_object_or_404
from decimal import Decimal
from tasks.api import get_current_user
from . import models
from .schemas import (
    ProductCreate, ProductOut, ProductUpdate,
    CartItemIn, CartItemOut, OrderOut, OrderItemOut, OrderStatusUpdate
)

router = Router()


@router.post('/products/', response=ProductOut)
def create_product(request: Any, data: ProductCreate, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    p = models.Product.objects.create(
        owner=user,
        name=data.name,
        description=data.description or '',
        category=data.category or '',
        price=Decimal(str(data.price)),
        stock=data.stock,
    )
    return ProductOut.from_orm(p)


@router.get('/products/', response=List[ProductOut])
def list_products(request: Any,
                  q: Optional[str] = Query(None),
                  category: Optional[str] = Query(None),
                  min_price: Optional[float] = Query(None),
                  max_price: Optional[float] = Query(None),
                  sort_by: Optional[str] = Query('created_at')):
    qs = models.Product.objects.all()
    if q:
        qs = qs.filter(name__icontains=q)
    if category:
        qs = qs.filter(category__iexact=category)
    if min_price is not None:
        qs = qs.filter(price__gte=Decimal(str(min_price)))
    if max_price is not None:
        qs = qs.filter(price__lte=Decimal(str(max_price)))
    if sort_by not in ('created_at', 'price', 'name'):
        sort_by = 'created_at'
    qs = qs.order_by(sort_by)
    return [ProductOut.from_orm(p) for p in qs]


@router.get('/products/{product_id}/', response=ProductOut)
def get_product(request: Any, product_id: int) -> Any:
    p = get_object_or_404(models.Product, pk=product_id)
    return ProductOut.from_orm(p)


@router.put('/products/{product_id}/', response=ProductOut)
def update_product(request: Any, product_id: int, data: ProductUpdate, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    p = get_object_or_404(models.Product, pk=product_id, owner=user)
    if data.name is not None:
        p.name = data.name
    if data.description is not None:
        p.description = data.description
    if data.category is not None:
        p.category = data.category
    if data.price is not None:
        p.price = Decimal(str(data.price))
    if data.stock is not None:
        p.stock = data.stock
    p.save()
    return ProductOut.from_orm(p)


@router.delete('/products/{product_id}/')
def delete_product(request: Any, product_id: int, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    p = get_object_or_404(models.Product, pk=product_id, owner=user)
    p.delete()
    return {'ok': True}


@router.post('/cart/add/', response=CartItemOut)
def add_to_cart(request: Any, data: CartItemIn, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    product = get_object_or_404(models.Product, pk=data.product_id)
    obj, created = models.CartItem.objects.get_or_create(user=user, product=product,
                                                         defaults={'quantity': data.quantity})
    if not created:
        obj.quantity += data.quantity
        obj.save()
    return CartItemOut(id=obj.id, product_id=product.id, quantity=obj.quantity)


@router.post('/cart/remove/')
def remove_from_cart(request: Any, data: CartItemIn, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    try:
        obj = models.CartItem.objects.get(
            user=user, product_id=data.product_id)
    except models.CartItem.DoesNotExist:
        return {'detail': 'Not in cart'}
    if data.quantity >= obj.quantity:
        obj.delete()
    else:
        obj.quantity -= data.quantity
        obj.save()
    return {'ok': True}


@router.get('/cart/', response=List[CartItemOut])
def view_cart(request: Any, authorization: Optional[str] = Header(None)) -> List[CartItemOut]:
    user = get_current_user(authorization)
    if not user:
        return []
    items = models.CartItem.objects.filter(user=user).select_related('product')
    return [CartItemOut(id=i.id, product_id=i.product.id, quantity=i.quantity) for i in items]


@router.post('/checkout/', response=OrderOut)
def checkout(request: Any, authorization: Optional[str] = Header(None)) -> Any:
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    items = models.CartItem.objects.filter(user=user).select_related('product')
    if not items.exists():
        return {'detail': 'Cart is empty'}
    total = Decimal('0.00')
    order = models.Order.objects.create(user=user, total=Decimal('0.00'))
    order_items = []
    for ci in items:
        price = ci.product.price
        qty = ci.quantity
        total += price * qty
        oi = models.OrderItem.objects.create(
            order=order, product=ci.product, quantity=qty, price=price)
        order_items.append(oi)
        # reduce stock
        if ci.product.stock >= qty:
            ci.product.stock -= qty
            ci.product.save()
    order.total = total
    order.save()
    items.delete()
    return OrderOut(
        id=order.id,
        user_id=user.id,
        status=order.status,
        total=float(order.total),
        created_at=order.created_at,
        items=[OrderItemOut(product_id=oi.product.id, quantity=oi.quantity, price=float(
            oi.price)) for oi in order_items]
    )


@router.get('/orders/', response=List[OrderOut])
def list_orders(request, authorization: Optional[str] = Header(None)):
    user = get_current_user(authorization)
    if not user:
        return []
    qs = models.Order.objects.filter(user=user).prefetch_related('items')
    result = []
    for o in qs:
        items = [OrderItemOut(product_id=i.product.id, quantity=i.quantity, price=float(
            i.price)) for i in o.items.all()]
        result.append(OrderOut(id=o.id, user_id=o.user.id, status=o.status, total=float(
            o.total), created_at=o.created_at, items=items))
    return result


@router.get('/orders/{order_id}/', response=OrderOut)
def get_order(request, order_id: int, authorization: Optional[str] = Header(None)):
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    order = get_object_or_404(models.Order, pk=order_id)
    if order.user != user and not user.is_staff:
        return {'detail': 'Forbidden'}
    items = [OrderItemOut(product_id=i.product.id, quantity=i.quantity, price=float(
        i.price)) for i in order.items.all()]
    return OrderOut(id=order.id, user_id=order.user.id, status=order.status, total=float(order.total), created_at=order.created_at, items=items)


@router.put('/orders/{order_id}/status', response=OrderOut)
def update_order_status(request, order_id: int, data: OrderStatusUpdate, authorization: Optional[str] = Header(None)):
    user = get_current_user(authorization)
    if not user:
        return {'detail': 'Authentication required'}
    order = get_object_or_404(models.Order, pk=order_id)
    if not (user.is_staff or order.user == user):
        return {'detail': 'Forbidden'}
    if data.status not in dict(models.Order.STATUS_CHOICES):
        return {'detail': 'Invalid status'}
    order.status = data.status
    order.save()
    items = [OrderItemOut(product_id=i.product.id, quantity=i.quantity, price=float(
        i.price)) for i in order.items.all()]
    return OrderOut(id=order.id, user_id=order.user.id, status=order.status, total=float(order.total), created_at=order.created_at, items=items)
