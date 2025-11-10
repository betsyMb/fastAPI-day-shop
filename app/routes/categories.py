from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import uuid
from datetime import datetime

from app.database import get_db
from app.models import Category as CategoryModel, User
from app.schemas import Category, CategoryCreate
from app.auth import require_admin

router = APIRouter(prefix="/categories", tags=["categories"])

@router.get("/", response_model=List[Category])
def get_categories(db: Session = Depends(get_db)):
    categories = db.query(CategoryModel).filter(CategoryModel.is_active == True).all()
    return categories

@router.post("/", response_model=Category, status_code=status.HTTP_201_CREATED)
def create_category(category: CategoryCreate, db: Session = Depends(get_db)):
    existing_category = db.query(CategoryModel).filter(
        CategoryModel.name == category.name,
        CategoryModel.is_active == True
    ).first()
    if existing_category:
        raise HTTPException(status_code=400, detail="Category already exists")

    db_category = CategoryModel(**category.dict())
    db.add(db_category)
    db.commit()
    db.refresh(db_category)
    return db_category

@router.put("/{category_id}", response_model=Category)
def update_category(
    category_id: uuid.UUID,
    category_update: CategoryCreate,
    db: Session = Depends(get_db)
):
    category = db.query(CategoryModel).filter(
        CategoryModel.id == category_id,
        CategoryModel.is_active == True
    ).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    # Verificar si el nuevo nombre ya existe
    if category_update.name != category.name:
        existing_category = db.query(CategoryModel).filter(
            CategoryModel.name == category_update.name,
            CategoryModel.is_active == True
        ).first()
        if existing_category:
            raise HTTPException(status_code=400, detail="Category name already exists")

    for field, value in category_update.dict().items():
        setattr(category, field, value)

    db.commit()
    db.refresh(category)
    return category

@router.delete("/{category_id}")
def delete_category(
    category_id: uuid.UUID,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    category = db.query(CategoryModel).filter(CategoryModel.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    # Soft delete
    category.soft_delete()
    db.commit()

    return {"message": "Category deleted successfully (soft delete)"}

@router.patch("/{category_id}/restore", dependencies=[Depends(require_admin)])
def restore_category(
    category_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    category = db.query(CategoryModel).filter(CategoryModel.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    category.restore()
    db.commit()

    return {"message": "Category restored successfully"}

# Admin endpoints para ver categorías eliminadas
@router.get("/admin/deleted", response_model=List[Category])
def get_deleted_categories(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    categories = db.query(CategoryModel).filter(CategoryModel.is_active == False).all()
    return categories