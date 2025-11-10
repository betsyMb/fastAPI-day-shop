# from pydantic import BaseModel, EmailStr, ConfigDict, field_validator
# from typing import List, Optional, Dict, Any
# from datetime import datetime
# import uuid
# from enum import Enum
#
# # Enums
# class Size(str, Enum):
#     XS = "XS"
#     S = "S"
#     M = "M"
#     L = "L"
#     XL = "XL"
#     XXL = "XXL"
#     XXXL = "XXXL"
#
# class Gender(str, Enum):
#     men = "men"
#     women = "women"
#     kid = "kid"
#     unisex = "unisex"
#
# class Role(str, Enum):
#     admin = "admin"
#     counter = "counter"
#     user = "user"
#
# # Category Schemas
# class CategoryBase(BaseModel):
#     name: str
#
# class CategoryCreate(CategoryBase):
#     pass
#
# class Category(CategoryBase):
#     id: uuid.UUID
#
#     model_config = ConfigDict(from_attributes=True)
#
# from pydantic import BaseModel, ConfigDict
# from typing import List, Optional
# import uuid
# from datetime import datetime
#
# class ProductImageResponse(BaseModel):
#     id: int
#     url: str
#     product_id: str
#
# class ProductResponse(BaseModel):
#     id: str
#     title: str
#     description: str
#     in_stock: int
#     price: float
#     sizes: List[str]
#     slug: str
#     tags: List[str]
#     gender: str
#     category_id: str
#     images: List[ProductImageResponse] = []
#     is_active: Optional[bool] = True
#     created_at: Optional[str] = None
#     updated_at: Optional[str] = None
#
# class ProductCreate(BaseModel):
#     title: str
#     description: str
#     in_stock: int
#     price: float
#     sizes: List[str]
#     slug: str
#     tags: List[str]
#     gender: str
#     category_id: str
#     images: Optional[List[Dict[str, str]]] = []
#
# class ProductUpdate(BaseModel):
#     title: Optional[str] = None
#     description: Optional[str] = None
#     in_stock: Optional[int] = None
#     price: Optional[float] = None
#     sizes: Optional[List[str]] = None
#     slug: Optional[str] = None
#     tags: Optional[List[str]] = None
#     gender: Optional[str] = None
#     category_id: Optional[str] = None
#
#
# # User Schemas
# class UserBase(BaseModel):
#     name: str
#     email: EmailStr
#     role: Role = Role.user
#     image: Optional[str] = None
#
# class UserCreate(UserBase):
#     password: str
#
# class UserLogin(BaseModel):
#     email: EmailStr
#     password: str
#
# class UserResponse(UserBase):
#     id: uuid.UUID
#     email_verified: Optional[datetime] = None
#
#     model_config = ConfigDict(from_attributes=True)
#
# # ✅ AGREGAR CLASE User (alias de UserResponse para compatibilidad)
# User = UserResponse  # Para mantener compatibilidad con imports existentes
#
# class Token(BaseModel):
#     access_token: str
#     token_type: str
#
# class TokenData(BaseModel):
#     user_id: Optional[str] = None
#
# # Address Schemas
# class UserAddressBase(BaseModel):
#     first_name: str
#     last_name: str
#     address: str
#     address2: Optional[str] = None
#     postal_code: str
#     phone: str
#     city: str
#     country_id: str
#
# class UserAddressCreate(UserAddressBase):
#     pass
#
# class UserAddressResponse(UserAddressBase):
#     id: uuid.UUID
#
#     model_config = ConfigDict(from_attributes=True)
#
# class UserWithAddress(UserResponse):
#     address: Optional[UserAddressResponse] = None
#
# # Order Schemas
# class OrderItemBase(BaseModel):
#     quantity: int
#     price: float
#     size: Size
#     product_id: uuid.UUID
#
# class OrderItemResponse(OrderItemBase):
#     id: uuid.UUID
#     order_id: uuid.UUID
#     product: Optional[ProductResponse] = None  # ✅ Usar ProductResponse existente
#
#     model_config = ConfigDict(from_attributes=True)
#
# class OrderItem(OrderItemBase):
#     id: uuid.UUID
#     model_config = ConfigDict(from_attributes=True)
#
# class OrderBase(BaseModel):
#     sub_total: float
#     tax: float
#     total: float
#     items_in_order: int
#     user_id: uuid.UUID
#
# class OrderCreate(OrderBase):
#     order_items: List[OrderItemBase]
#     address: UserAddressCreate
#
# class OrderResponse(OrderBase):
#     id: uuid.UUID
#     is_paid: bool = False
#     is_active: bool = True
#     paid_at: Optional[datetime] = None
#     cancelled_at: Optional[datetime] = None
#     created_at: datetime
#     updated_at: datetime
#     order_items: List[OrderItemResponse] = []
#     order_address: Optional[UserAddressResponse] = None
#
#     model_config = ConfigDict(from_attributes=True)
#
# Order = OrderResponse
# OrderSchema = OrderResponse
#
#
# # Función helper para convertir productos de la base de datos
# def convert_product_to_response(product) -> Dict[str, Any]:
#     """Convierte un producto de SQLAlchemy a un diccionario compatible con el schema"""
#
#     # Convertir imágenes si existen
#     images = []
#     if hasattr(product, 'images') and product.images:
#         for image in product.images:
#             images.append({
#                 "id": image.id,
#                 "url": image.url,
#                 "product_id": str(image.product_id) if image.product_id else None
#             })
#
#     # Construir el diccionario del producto
#     product_dict = {
#         "id": str(product.id),
#         "title": product.title,
#         "description": product.description,
#         "in_stock": product.in_stock,
#         "price": float(product.price),
#         "sizes": product.sizes if product.sizes else [],
#         "slug": product.slug,
#         "tags": product.tags if product.tags else [],
#         "gender": product.gender,
#         "category_id": str(product.category_id),
#         "images": images,
#         "is_active": getattr(product, 'is_active', True),
#     }
#
#     # Agregar campos de timestamp si existen
#     if hasattr(product, 'created_at') and product.created_at:
#         product_dict["created_at"] = product.created_at.isoformat()
#
#     if hasattr(product, 'updated_at') and product.updated_at:
#         product_dict["updated_at"] = product.updated_at.isoformat()
#
#     return product_dict

from pydantic import BaseModel, EmailStr, ConfigDict, field_validator
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid
from enum import Enum

# Enums
class Size(str, Enum):
    XS = "XS"
    S = "S"
    M = "M"
    L = "L"
    XL = "XL"
    XXL = "XXL"
    XXXL = "XXXL"

class Gender(str, Enum):
    men = "men"
    women = "women"
    kid = "kid"
    accessories = "accessories"

class Role(str, Enum):
    admin = "admin"
    counter = "counter"
    user = "user"

# Category Schemas
class CategoryBase(BaseModel):
    name: str

class CategoryCreate(CategoryBase):
    pass

class Category(CategoryBase):
    id: uuid.UUID

    model_config = ConfigDict(from_attributes=True)

class ProductImageResponse(BaseModel):
    id: int
    url: str
    product_id: str

    @field_validator('product_id', mode='before')
    @classmethod
    def convert_uuid_to_string(cls, v):
        if isinstance(v, uuid.UUID):
            return str(v)
        return v

    model_config = ConfigDict(from_attributes=True)

class ProductResponse(BaseModel):
    id: str
    title: str
    description: str
    in_stock: int
    price: float
    sizes: List[str]
    slug: str
    tags: List[str]
    gender: str
    category_id: str
    images: List[ProductImageResponse] = []
    is_active: Optional[bool] = True
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    @field_validator('id', 'category_id', mode='before')
    @classmethod
    def convert_uuid_to_string(cls, v):
        if isinstance(v, uuid.UUID):
            return str(v)
        return v

    model_config = ConfigDict(from_attributes=True)

class ProductCreate(BaseModel):
    title: str
    description: str
    in_stock: int
    price: float
    sizes: List[str]
    slug: str
    tags: List[str]
    gender: str
    category_id: str
    images: Optional[List[Dict[str, str]]] = []

class ProductUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    in_stock: Optional[int] = None
    price: Optional[float] = None
    sizes: Optional[List[str]] = None
    slug: Optional[str] = None
    tags: Optional[List[str]] = None
    gender: Optional[str] = None
    category_id: Optional[str] = None


# User Schemas
class UserBase(BaseModel):
    name: str
    email: EmailStr
    role: Role = Role.user
    image: Optional[str] = None

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(UserBase):
    id: uuid.UUID
    email_verified: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

# ✅ AGREGAR CLASE User (alias de UserResponse para compatibilidad)
User = UserResponse  # Para mantener compatibilidad con imports existentes

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    user_id: Optional[str] = None

# Address Schemas
class UserAddressBase(BaseModel):
    first_name: str
    last_name: str
    address: str
    address2: Optional[str] = None
    postal_code: str
    phone: str
    city: str
    country_id: str

class UserAddressCreate(UserAddressBase):
    pass

class UserAddressResponse(UserAddressBase):
    id: uuid.UUID

    model_config = ConfigDict(from_attributes=True)

class UserWithAddress(UserResponse):
    address: Optional[UserAddressResponse] = None

# Order Schemas
class OrderItemBase(BaseModel):
    quantity: int
    price: float
    size: Size
    product_id: uuid.UUID

class OrderItemResponse(OrderItemBase):
    id: uuid.UUID
    order_id: uuid.UUID
    product: Optional[ProductResponse] = None  # ✅ Usar ProductResponse existente

    model_config = ConfigDict(from_attributes=True)

class OrderItem(OrderItemBase):
    id: uuid.UUID
    model_config = ConfigDict(from_attributes=True)

class OrderBase(BaseModel):
    sub_total: float
    tax: float
    total: float
    items_in_order: int
    user_id: uuid.UUID

class OrderCreate(OrderBase):
    order_items: List[OrderItemBase]
    address: UserAddressCreate

class OrderResponse(OrderBase):
    id: uuid.UUID
    is_paid: bool = False
    is_active: bool = True
    paid_at: Optional[datetime] = None
    cancelled_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    order_items: List[OrderItemResponse] = []
    order_address: Optional[UserAddressResponse] = None

    model_config = ConfigDict(from_attributes=True)

Order = OrderResponse
OrderSchema = OrderResponse


# Función helper para convertir productos de la base de datos
def convert_product_to_response(product) -> Dict[str, Any]:
    """Convierte un producto de SQLAlchemy a un diccionario compatible con el schema"""

    # Convertir imágenes si existen
    images = []
    if hasattr(product, 'images') and product.images:
        for image in product.images:
            images.append({
                "id": image.id,
                "url": image.url,
                "product_id": str(image.product_id) if image.product_id else None
            })

    # Construir el diccionario del producto
    product_dict = {
        "id": str(product.id),
        "title": product.title,
        "description": product.description,
        "in_stock": product.in_stock,
        "price": float(product.price),
        "sizes": product.sizes if product.sizes else [],
        "slug": product.slug,
        "tags": product.tags if product.tags else [],
        "gender": product.gender,
        "category_id": str(product.category_id),
        "images": images,
        "is_active": getattr(product, 'is_active', True),
    }

    # Agregar campos de timestamp si existen
    if hasattr(product, 'created_at') and product.created_at:
        product_dict["created_at"] = product.created_at.isoformat()

    if hasattr(product, 'updated_at') and product.updated_at:
        product_dict["updated_at"] = product.updated_at.isoformat()

    return product_dict