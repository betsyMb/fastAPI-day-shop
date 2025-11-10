from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Enum as SQLEnum, Table, Text, ARRAY
from sqlalchemy.dialects.postgresql import UUID, ENUM
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime
from app.database import Base
import enum

from sqlalchemy import Boolean, Column, DateTime
from datetime import datetime

class SoftDeleteMixin:
    """Mixin para agregar soft delete a cualquier modelo"""
    is_active = Column(Boolean, default=True)
    deleted_at = Column(DateTime, nullable=True)

    def soft_delete(self):
        """Marca el registro como eliminado"""
        self.is_active = False
        self.deleted_at = datetime.utcnow()

    def restore(self):
        """Restaura un registro eliminado"""
        self.is_active = True
        self.deleted_at = None

# Enums
class Size(enum.Enum):
    XS = "XS"
    S = "S"
    M = "M"
    L = "L"
    XL = "XL"
    XXL = "XXL"
    XXXL = "XXXL"

class Gender(enum.Enum):
    men = "men"
    women = "women"
    kid = "kid"
    accessories = "accessories"

class Role(enum.Enum):
    admin = "admin"
    counter = "counter"
    user = "user"

class Category(Base, SoftDeleteMixin):
    __tablename__ = "categories"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, unique=True, index=True)

    products = relationship("Product", back_populates="category")
    is_active = Column(Boolean, default=True)
    deleted_at = Column(DateTime, nullable=True)

class Product(Base, SoftDeleteMixin):
    __tablename__ = "products"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String, index=True)
    description = Column(Text)
    in_stock = Column(Integer)
    price = Column(Float, default=0)
    sizes = Column(ARRAY(SQLEnum(Size)), default=[])
    slug = Column(String, unique=True, index=True)
    tags = Column(ARRAY(String), default=[])
    gender = Column(SQLEnum(Gender))
    category_id = Column(UUID(as_uuid=True), ForeignKey("categories.id"))

    category = relationship("Category", back_populates="products")
    order_items = relationship("OrderItem", back_populates="product")
    is_active = Column(Boolean, default=True)
    deleted_at = Column(DateTime, nullable=True)

    images = relationship("ProductImage", back_populates="product", cascade="all, delete-orphan")


class ProductImage(Base):
    __tablename__ = "product_images"

    id = Column(Integer, primary_key=True, index=True)
    url = Column(String, nullable=False)
    product_id = Column(UUID, ForeignKey("products.id"), nullable=False)

    product = relationship("Product", back_populates="images")

class User(Base, SoftDeleteMixin):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String)
    email = Column(String, unique=True, index=True)
    email_verified = Column(DateTime, nullable=True)
    password = Column(String)
    role = Column(SQLEnum(Role), default=Role.user)
    image = Column(String, nullable=True)

    # ✅ CORREGIDO: Especificar foreign_keys en TODAS las relaciones
    orders = relationship("Order", back_populates="user", foreign_keys="[Order.user_id]")
    address = relationship("UserAddress", back_populates="user", uselist=False)
    cancelled_orders = relationship("Order", back_populates="cancelled_by_user", foreign_keys="[Order.cancelled_by]")

    is_active = Column(Boolean, default=True)
    deleted_at = Column(DateTime, nullable=True)

class Country(Base):
    __tablename__ = "countries"

    id = Column(String, primary_key=True)
    name = Column(String)

    user_addresses = relationship("UserAddress", back_populates="country")
    order_addresses = relationship("OrderAddress", back_populates="country")

class UserAddress(Base):
    __tablename__ = "user_addresses"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    first_name = Column(String)
    last_name = Column(String)
    address = Column(String)
    address2 = Column(String, nullable=True)
    postal_code = Column(String)
    phone = Column(String)
    city = Column(String)
    country_id = Column(String, ForeignKey("countries.id"))
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), unique=True)

    country = relationship("Country", back_populates="user_addresses")
    user = relationship("User", back_populates="address")

class Order(Base, SoftDeleteMixin):
    __tablename__ = "orders"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    sub_total = Column(Float)
    tax = Column(Float)
    total = Column(Float)
    items_in_order = Column(Integer)
    is_paid = Column(Boolean, default=False)
    paid_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    transaction_id = Column(String, nullable=True)

    # Campos para cancelación
    is_active = Column(Boolean, default=True)
    cancelled_at = Column(DateTime, nullable=True)
    cancelled_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    deleted_at = Column(DateTime, nullable=True)

    # ✅ CORREGIDO: Usar strings para foreign_keys
    user = relationship("User", back_populates="orders", foreign_keys=[user_id])
    cancelled_by_user = relationship("User", back_populates="cancelled_orders", foreign_keys=[cancelled_by])

    order_items = relationship("OrderItem", back_populates="order")
    order_address = relationship("OrderAddress", back_populates="order", uselist=False)

class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    quantity = Column(Integer)
    price = Column(Float)
    size = Column(SQLEnum(Size))
    order_id = Column(UUID(as_uuid=True), ForeignKey("orders.id"))
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"))

    order = relationship("Order", back_populates="order_items")
    product = relationship("Product", back_populates="order_items")

class OrderAddress(Base):
    __tablename__ = "order_addresses"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    first_name = Column(String)
    last_name = Column(String)
    address = Column(String)
    address2 = Column(String, nullable=True)
    postal_code = Column(String)
    city = Column(String)
    phone = Column(String)
    country_id = Column(String, ForeignKey("countries.id"))
    order_id = Column(UUID(as_uuid=True), ForeignKey("orders.id"), unique=True)

    country = relationship("Country", back_populates="order_addresses")
    order = relationship("Order", back_populates="order_address")