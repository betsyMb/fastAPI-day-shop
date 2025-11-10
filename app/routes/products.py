from fastapi import APIRouter, Depends, HTTPException, status, File, UploadFile
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
import os
from app.database import get_db
from app.models import Product as ProductModel, ProductImage as ProductImageModel, User
from datetime import datetime
import shutil

from app.schemas import (
    ProductResponse,
    ProductCreate,
    ProductUpdate,
    convert_product_to_response
)

from app.auth import get_current_user, require_admin, require_counter
from fastapi import Query


router = APIRouter(prefix="/products", tags=["products"])

# Tus endpoints aquí...
@router.get("/", response_model=List[ProductResponse])
def get_products(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    try:
        products = db.query(ProductModel).offset(skip).limit(limit).all()
        print(f"📦 Encontrados {len(products)} productos")
        
        # Convertir cada producto usando la función helper
        converted_products = []
        for product in products:
            converted_product = convert_product_to_response(product)
            converted_products.append(converted_product)
            print(f"✅ Producto convertido: {converted_product['title']}")
        
        return converted_products
        
    except Exception as e:
        print(f"❌ Error en get_products: {str(e)}")
        raise HTTPException(status_code=500, detail="Error retrieving products")

@router.get("/sold")
def get_sold_products(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(12, ge=1, le=100),
    current_user: User = Depends(require_counter),
    db: Session = Depends(get_db)
):
    skip = (page - 1) * limit

    try:
        print("✅ /sold endpoint llamado correctamente")

        # Importar aquí para evitar problemas de importación circular
        from app.models import Order, OrderItem
        from sqlalchemy import func

        print("🔍 Construyendo query...")

        # Query más simple para debug
        query = db.query(
            ProductModel.id.label("product_id"),
            ProductModel.title,
            ProductModel.price,
            ProductModel.gender,
            ProductModel.sizes,
            func.sum(OrderItem.quantity).label("total_sold"),
            func.count(OrderItem.order_id.distinct()).label("orders_count"),
            func.max(Order.created_at).label("last_sold_date")
        ).join(
            OrderItem, OrderItem.product_id == ProductModel.id
        ).join(
            Order, Order.id == OrderItem.order_id
        ).group_by(
            ProductModel.id
        )

        print("✅ Query construida")

        # Aplicar filtros de fecha
        if start_date:
            print(f"🔍 Aplicando filtro fecha inicio: {start_date}")
            start_datetime = datetime.fromisoformat(start_date)
            query = query.filter(Order.created_at >= start_datetime)

        if end_date:
            print(f"🔍 Aplicando filtro fecha fin: {end_date}")
            end_datetime = datetime.fromisoformat(end_date)
            query = query.filter(Order.created_at <= end_datetime)

        # Paginación
        print("🔍 Ejecutando query...")
        total_products = query.count()
        products = query.offset(skip).limit(limit).all()

        print(f"✅ Encontrados {len(products)} productos vendidos")

        # Convertir a formato de respuesta
        sold_products = []
        for product in products:
            print(f"🔍 Procesando producto: {product.title}")

            # Obtener imágenes por separado para simplificar
            product_with_images = db.query(ProductModel).filter(ProductModel.id == product.product_id).first()
            images = []
            if product_with_images and product_with_images.images:
                for image in product_with_images.images:
                    images.append({
                        "id": image.id,
                        "url": image.url,
                        "product_id": str(image.product_id) if image.product_id else None
                    })

            sold_products.append({
                "product_id": str(product.product_id),
                "title": product.title,
                "images": images,
                "price": float(product.price),
                "gender": product.gender,
                "sizes": product.sizes if product.sizes else [],
                "total_sold": product.total_sold if product.total_sold else 0,
                "orders_count": product.orders_count if product.orders_count else 0,
                "last_sold_date": product.last_sold_date.isoformat() if product.last_sold_date else None
            })

        total_pages = (total_products + limit - 1) // limit if total_products > 0 else 1

        print(f"✅ Retornando {len(sold_products)} productos")

        return {
            "products": sold_products,
            "current_page": page,
            "total_pages": total_pages,
            "total_products": total_products
        }

    except Exception as e:
        print(f"❌ Error completo en get_sold_products: {str(e)}")
        import traceback
        print("🔍 Traceback completo:")
        traceback.print_exc()
        return {
            "products": [],
            "current_page": page,
            "total_pages": 1,
            "total_products": 0
        }

@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: uuid.UUID, db: Session = Depends(get_db)):
    try:
        product = db.query(ProductModel).filter(ProductModel.id == product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        
        print(f"✅ Producto encontrado: {product.title}")
        return convert_product_to_response(product)
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error en get_product: {str(e)}")
        raise HTTPException(status_code=500, detail="Error retrieving product")

@router.put("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: uuid.UUID,
    product_update: ProductUpdate,
    db: Session = Depends(get_db)
):
    try:
        print(f"🔄 Actualizando producto: {product_id}")
        print(f"📥 Datos recibidos: {product_update.dict(exclude_unset=True)}")
        
        product = db.query(ProductModel).filter(ProductModel.id == product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")

        # Verificar slug único
        update_data = product_update.dict(exclude_unset=True)
        if 'slug' in update_data and update_data['slug'] != product.slug:
            existing = db.query(ProductModel).filter(
                ProductModel.slug == update_data['slug'],
                ProductModel.id != product_id
            ).first()
            if existing:
                raise HTTPException(status_code=400, detail="Slug already exists")

        # Actualizar campos
        for field, value in update_data.items():
            setattr(product, field, value)

        db.commit()
        db.refresh(product)
        print(f"✅ Producto actualizado: {product.title}")
        
        return convert_product_to_response(product)
        
    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        print(f"❌ Error en update_product: {str(e)}")
        raise HTTPException(status_code=500, detail="Error updating product")

@router.post("/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    try:
        # Verificar slug único
        existing_product = db.query(ProductModel).filter(ProductModel.slug == product.slug).first()
        if existing_product:
            raise HTTPException(status_code=400, detail="Slug already exists")

        # Crear producto sin imágenes
        product_data = product.dict(exclude={'images'})
        db_product = ProductModel(**product_data)
        db.add(db_product)
        db.commit()
        db.refresh(db_product)

        return convert_product_to_response(db_product)

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail="Error creating product")

# Endpoint separado para agregar imágenes a un producto existente
@router.post("/{product_id}/images/urls")
def add_product_image_urls(
    product_id: uuid.UUID,
    image_urls: List[str],
    db: Session = Depends(get_db)
):
    try:
        product = db.query(ProductModel).filter(ProductModel.id == product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")

        for url in image_urls:
            db_image = ProductImageModel(url=url, product_id=product_id)
            db.add(db_image)

        db.commit()
        db.refresh(product)

        return convert_product_to_response(product)

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail="Error adding images")

# Configuración para guardar imágenes
UPLOAD_DIR = "uploads/products"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/{product_id}/images")
async def upload_product_image(
    product_id: uuid.UUID,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    try:
        # Verificar que el producto existe
        product = db.query(ProductModel).filter(ProductModel.id == product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")

        # Generar nombre único para el archivo
        file_extension = file.filename.split('.')[-1] if '.' in file.filename else 'jpg'
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{product_id}_{timestamp}.{file_extension}"
        file_path = os.path.join(UPLOAD_DIR, filename)

        # Guardar el archivo
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Crear URL accesible (ajusta según tu configuración)
        file_url = f"/static/products/{filename}"

        # Guardar en la base de datos
        db_image = ProductImageModel(
            url=file_url,
            product_id=product_id
        )
        db.add(db_image)
        db.commit()
        db.refresh(db_image)

        return {
            "message": "Image uploaded successfully",
            "image": {
                "id": db_image.id,
                "url": db_image.url,
                "product_id": str(db_image.product_id)
            }
        }

    except Exception as e:
        db.rollback()
        print(f"❌ Error uploading image: {str(e)}")
        raise HTTPException(status_code=500, detail="Error uploading image")

@router.get("/slug/{slug}/stock")
def get_stock_by_slug(slug: str, db: Session = Depends(get_db)):
    try:
        print(f"🔍 Buscando stock para slug: {slug}")

        product = db.query(ProductModel).filter(ProductModel.slug == slug).first()
        if not product:
            print(f"❌ Producto no encontrado para slug: {slug}")
            return {"stock": 0}

        print(f"✅ Producto encontrado: {product.title}, Stock: {product.in_stock}")
        return {"stock": product.in_stock}

    except Exception as e:
        print(f"❌ Error en get_stock_by_slug: {str(e)}")
        raise HTTPException(status_code=500, detail="Error retrieving stock")