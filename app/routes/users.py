from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
from datetime import timedelta
from app.database import get_db
from app.models import User, UserAddress, Country, Role
from app.schemas import (
    UserCreate, UserResponse, UserLogin, Token,
    UserWithAddress, UserAddressCreate, UserAddressResponse
)
from app.auth import (
    get_password_hash, verify_password, create_access_token,
    get_current_user, require_admin, require_counter
)

router = APIRouter(prefix="/users", tags=["users"])

# AUTH ENDPOINTS
@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user: UserCreate, db: Session = Depends(get_db)):
    try:
        print(f"🔍 Intentando registrar usuario: {user.email}")

        # Verificar si el email ya existe
        existing_user = db.query(User).filter(User.email == user.email).first()
        if existing_user:
            print(f"❌ Email ya registrado: {user.email}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )

        # Hashear password
        print("🔐 Hasheando contraseña...")
        hashed_password = get_password_hash(user.password)
        print("✅ Contraseña hasheada correctamente")

        # Crear usuario
        print("👤 Creando objeto usuario...")
        db_user = User(
            name=user.name,
            email=user.email,
            password=hashed_password,
            role=user.role,
            image=user.image
        )

        print("💾 Guardando en base de datos...")
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        print(f"✅ Usuario creado exitosamente: {db_user.id}")

        return db_user

    except HTTPException:
        # Re-lanzar las excepciones HTTP que ya manejamos
        raise
    except Exception as e:
        print(f"❌ ERROR en registro: {str(e)}")
        print(f"❌ Tipo de error: {type(e).__name__}")
        import traceback
        print(f"❌ Traceback: {traceback.format_exc()}")

        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating user: {str(e)}"
        )

@router.post("/login", response_model=Token)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(
        User.email == credentials.email,
        User.is_active == True  # Solo usuarios activos pueden hacer login
    ).first()

    if not user or not verify_password(credentials.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    # ✅ Crear token con expiración correcta
    access_token_expires = timedelta(minutes=60 * 24)  # 24 horas
    access_token = create_access_token(
        data={"sub": str(user.id)},  # ✅ Asegurar que user.id es string
        expires_delta=access_token_expires
    )

    print(f"✅ Token creado para usuario: {user.email}")
    print(f"✅ Token: {access_token}")

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

# USER PROFILE ENDPOINTS
@router.get("/me", response_model=UserWithAddress)
def get_my_profile(current_user: User = Depends(get_current_user)):
    return current_user

@router.put("/me", response_model=UserResponse)
def update_my_profile(
    user_update: UserCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Verificar si el email ya existe (excluyendo el usuario actual)
    existing_user = db.query(User).filter(
        User.email == user_update.email,
        User.id != current_user.id
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Actualizar campos
    current_user.name = user_update.name
    current_user.email = user_update.email
    current_user.image = user_update.image

    # Solo admins pueden cambiar su propio rol
    if current_user.role == Role.admin:
        current_user.role = user_update.role

    # Si se proporciona nueva contraseña
    if user_update.password:
        current_user.password = get_password_hash(user_update.password)

    db.commit()
    db.refresh(current_user)

    return current_user

# USER ADDRESS ENDPOINTS
@router.post("/me/address", response_model=UserAddressResponse)
def create_my_address(
    address: UserAddressCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Verificar si el país existe
    country = db.query(Country).filter(Country.id == address.country_id).first()
    if not country:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Country not found"
        )

    # Verificar si ya tiene dirección
    existing_address = db.query(UserAddress).filter(UserAddress.user_id == current_user.id).first()

    if existing_address:
        # Actualizar dirección existente
        for field, value in address.dict().items():
            setattr(existing_address, field, value)
        db_address = existing_address
    else:
        # Crear nueva dirección
        db_address = UserAddress(**address.dict(), user_id=current_user.id)
        db.add(db_address)

    db.commit()
    db.refresh(db_address)

    return db_address

@router.get("/me/address", response_model=UserAddressResponse)
def get_my_address(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    address = db.query(UserAddress).filter(UserAddress.user_id == current_user.id).first()
    if not address:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Address not found"
        )
    return address

# ADMIN ENDPOINTS
@router.get("/", response_model=List[UserResponse])
def get_all_users(
    skip: int = 0,
    limit: int = 100,
    role: Optional[Role] = None,  # Nuevo parámetro para filtrar por rol
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    query = db.query(User)

    # Aplicar filtro por rol si se proporciona
    if role:
        query = query.filter(User.role == role)

    users = query.offset(skip).limit(limit).all()
    return users

@router.get("/{user_id}", response_model=UserWithAddress)
def get_user(
    user_id: uuid.UUID,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.put("/{user_id}/role")
def update_user_role(
    user_id: uuid.UUID,
    new_role: Role,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.role = new_role
    db.commit()

    return {"message": f"User role updated to {new_role}"}

# COUNTER ENDPOINTS
@router.get("/counter/customers", response_model=List[UserResponse])
def get_customers(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(require_counter),
    db: Session = Depends(get_db)
):
    # Counter solo puede ver usuarios (no admins)
    users = db.query(User).filter(User.role == Role.user).offset(skip).limit(limit).all()
    return users

@router.delete("/{user_id}")
def delete_user(
    user_id: uuid.UUID,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    # No permitir auto-eliminación
    if str(current_user.id) == str(user_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete your own account"
        )

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Soft delete
    user.soft_delete()
    db.commit()

    return {"message": "User deleted successfully (soft delete)"}

@router.patch("/{user_id}/restore", dependencies=[Depends(require_admin)])
def restore_user(
    user_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.restore()
    db.commit()

    return {"message": "User restored successfully"}

@router.get("/admin/deleted", response_model=List[UserResponse])
def get_deleted_users(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    users = db.query(User).filter(User.is_active == False).all()
    return users

# Actualizar el endpoint de login para verificar usuario activo
@router.post("/login", response_model=Token)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(
        User.email == credentials.email,
        User.is_active == True  # Solo usuarios activos pueden hacer login
    ).first()

    if not user or not verify_password(credentials.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    access_token = create_access_token(data={"sub": str(user.id)})

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }