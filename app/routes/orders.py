from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List
import uuid
from datetime import datetime

from app.database import get_db
from app.models import Order, OrderItem, OrderAddress, Product, User, Country
from app.schemas import Order as OrderSchema, OrderCreate, OrderItem as OrderItemSchema, UserAddressCreate, OrderResponse
from app.auth import get_current_user, require_admin, require_counter

from sqlalchemy.orm import joinedload
from sqlalchemy import text

router = APIRouter(prefix="/orders", tags=["orders"])

# USER ENDPOINTS
@router.post("/", response_model=OrderSchema, status_code=status.HTTP_201_CREATED)
def create_order(
    order_data: OrderCreate,
    address_data: UserAddressCreate,  # ✅ Agregar datos de dirección
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Verificar que todos los productos existen y tienen stock
    total_items = 0
    subtotal = 0.0

    for item in order_data.order_items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if not product:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Product {item.product_id} not found"
            )

        if product.in_stock < item.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Not enough stock for product {product.title}"
            )

        total_items += item.quantity
        subtotal += item.quantity * item.price

    # Calcular impuestos y total (ejemplo: 19% tax)
    tax = subtotal * 0.19
    total = subtotal + tax

    # Crear la orden
    db_order = Order(
        sub_total=subtotal,
        tax=tax,
        total=total,
        items_in_order=total_items,
        user_id=current_user.id
    )

    db.add(db_order)
    db.commit()
    db.refresh(db_order)

    # ✅ Crear dirección de la orden
    db_order_address = OrderAddress(
        first_name=address_data.first_name,
        last_name=address_data.last_name,
        address=address_data.address,
        address2=address_data.address2,
        postal_code=address_data.postal_code,
        phone=address_data.phone,
        city=address_data.city,
        country_id=address_data.country_id,
        order_id=db_order.id
    )
    db.add(db_order_address)

    # Crear items de la orden
    for item in order_data.order_items:
        db_item = OrderItem(
            quantity=item.quantity,
            price=item.price,
            size=item.size,
            order_id=db_order.id,
            product_id=item.product_id
        )
        db.add(db_item)

        # Actualizar stock del producto
        product = db.query(Product).filter(Product.id == item.product_id).first()
        product.in_stock -= item.quantity

    db.commit()

    return db_order

@router.get("/my-orders", response_model=List[OrderSchema])
def get_my_orders(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    orders = db.query(Order).filter(
        Order.user_id == current_user.id,
        Order.is_active == True
    ).all()
    return orders

@router.get("/my-orders/{order_id}", response_model=OrderResponse)
def get_my_order(
    order_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Cargar todas las relaciones necesarias
    order = db.query(Order).\
        options(
            joinedload(Order.order_items).joinedload(OrderItem.product).joinedload(Product.images)
        ).\
        filter(
            Order.id == order_id,
            Order.user_id == current_user.id
        ).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    # Debug: verificar que las imágenes se cargaron
    print(f"✅ Orden encontrada: {order.id}")
    for item in order.order_items:
        if item.product:
            print(f"   📦 Producto: {item.product.title}")
            if item.product.images:
                print(f"      🖼️  Imágenes: {len(item.product.images)}")
                for img in item.product.images:
                    print(f"         - {img.url}")
            else:
                print(f"      ❌ Sin imágenes")
        else:
            print(f"   ❌ Producto no cargado para item {item.id}")

    return order

# COUNTER ENDPOINTS
@router.get("/counter/all", response_model=List[OrderResponse])
def get_all_orders_sql_direct(
    skip: int = 0,
    limit: int = 100,
    include_cancelled: bool = Query(False, description="Incluir órdenes canceladas"),
    status_filter: str = Query(None, description="Filtro por estado: pending, paid, cancelled, all"),
    start_date: str = Query(None, description="Fecha inicio (YYYY-MM-DD)"),
    end_date: str = Query(None, description="Fecha fin (YYYY-MM-DD)"),
    current_user: User = Depends(require_counter),
    db: Session = Depends(get_db)
):
    """
    Obtener todas las órdenes con filtros avanzados
    """
    print(f"🔍 Filtros - skip={skip}, limit={limit}, include_cancelled={include_cancelled}, status_filter={status_filter}, start_date={start_date}, end_date={end_date}")

    # Construir consulta base
    sql = "SELECT * FROM orders WHERE 1=1"
    params = {"skip": skip, "limit": limit}

    # Filtro por estado
    if status_filter == "pending":
        sql += " AND is_paid = false AND is_active = true"
    elif status_filter == "paid":
        sql += " AND is_paid = true AND is_active = true"
    elif status_filter == "cancelled":
        sql += " AND is_active = false"
    elif status_filter == "all":
        # Mostrar todas sin filtrar por estado
        pass
    else:
        # Por defecto: mostrar solo activas (pendientes + pagadas)
        if not include_cancelled:
            sql += " AND is_active = true"

    # Filtro por fecha
    if start_date:
        sql += " AND created_at >= :start_date"
        params["start_date"] = f"{start_date} 00:00:00"

    if end_date:
        sql += " AND created_at <= :end_date"
        params["end_date"] = f"{end_date} 23:59:59"

    # Orden y paginación
    sql += " ORDER BY created_at DESC OFFSET :skip LIMIT :limit"

    print(f"🔍 SQL ejecutado: {sql}")
    print(f"🔍 Parámetros: {params}")

    # Ejecutar consulta SQL directa
    result = db.execute(text(sql), params)
    rows = result.fetchall()

    print(f"✅ Filas obtenidas: {len(rows)}")

    # Convertir filas a objetos Order
    orders_data = []
    for row in rows:
        order_dict = dict(row._mapping)
        status = "CANCELADA" if not order_dict['is_active'] else "PAGADA" if order_dict['is_paid'] else "PENDIENTE"
        print(f"   - Orden {order_dict['id']}: {status}")
        orders_data.append(order_dict)

    # Crear objetos Order manualmente
    orders = []
    for data in orders_data:
        order = Order(
            id=data['id'],
            sub_total=data['sub_total'],
            tax=data['tax'],
            total=data['total'],
            items_in_order=data['items_in_order'],
            is_paid=data['is_paid'],
            is_active=data['is_active'],
            paid_at=data['paid_at'],
            cancelled_at=data['cancelled_at'],
            created_at=data['created_at'],
            updated_at=data['updated_at'],
            user_id=data['user_id'],
            transaction_id=data['transaction_id'],
            cancelled_by=data['cancelled_by'],
            deleted_at=data['deleted_at']
        )
        orders.append(order)

    return orders

@router.patch("/counter/{order_id}/pay")
def mark_order_as_paid(
    order_id: uuid.UUID,
    current_user: User = Depends(require_counter),
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    order.is_paid = True
    order.paid_at = datetime.utcnow()
    db.commit()

    return {"message": "Order marked as paid"}

# ADMIN ENDPOINTS

@router.delete("/{order_id}")
def delete_order(
    order_id: uuid.UUID,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    # Soft delete en lugar de eliminar permanentemente
    order.soft_delete()
    db.commit()

    return {"message": "Order deleted successfully (soft delete)"}

@router.patch("/{order_id}/restore", dependencies=[Depends(require_admin)])
def restore_order(
    order_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    order.restore()
    db.commit()

    return {"message": "Order restored successfully"}

@router.get("/admin/deleted", response_model=List[OrderSchema])
def get_deleted_orders(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    orders = db.query(Order).filter(Order.is_active == False).all()
    return orders

@router.patch("/counter/{order_id}/cancel", response_model=OrderResponse)
def cancel_order(
    order_id: uuid.UUID,
    current_user: User = Depends(require_counter),
    db: Session = Depends(get_db)
):
    """
    Cancelar una orden y devolver los productos al inventario
    """
    try:
        print(f"🔄 Cancelando orden: {order_id}")

        order = db.query(Order).filter(Order.id == order_id).first()
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")

        if not order.is_active:
            raise HTTPException(status_code=400, detail="Order is already cancelled")

        # Devolver productos al inventario
        for order_item in order.order_items:
            product = db.query(Product).filter(Product.id == order_item.product_id).first()
            if product:
                product.in_stock += order_item.quantity
                print(f"✅ Stock restaurado: {product.title} +{order_item.quantity} unidades")

        # Marcar orden como cancelada
        order.is_active = False
        order.cancelled_at = datetime.utcnow()
        order.cancelled_by = current_user.id

        db.commit()
        db.refresh(order)

        print(f"✅ Orden cancelada: {order_id}")
        return order

    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        print(f"❌ Error cancelando orden: {str(e)}")
        raise HTTPException(status_code=500, detail="Error cancelling order")

@router.patch("/counter/{order_id}/toggle-payment", response_model=OrderResponse)
def toggle_order_payment(
    order_id: uuid.UUID,
    current_user: User = Depends(require_counter),
    db: Session = Depends(get_db)
):
    """
    Alternar el estado de pago de una orden
    """
    try:
        print(f"🔄 Alternando estado de pago para orden: {order_id}")

        order = db.query(Order).filter(Order.id == order_id).first()
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")

        if not order.is_active:
            raise HTTPException(status_code=400, detail="Cannot modify cancelled order")

        # Alternar estado de pago
        order.is_paid = not order.is_paid
        if order.is_paid:
            order.paid_at = datetime.utcnow()
            print(f"✅ Orden marcada como pagada: {order_id}")
        else:
            order.paid_at = None
            print(f"✅ Orden marcada como no pagada: {order_id}")

        db.commit()
        db.refresh(order)

        return order

    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        print(f"❌ Error alternando estado de pago: {str(e)}")
        raise HTTPException(status_code=500, detail="Error updating payment status")