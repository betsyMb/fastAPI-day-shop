import sys
import os
from sqlalchemy.orm import Session

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal, engine
from app.models import Base, User, Category, Product, ProductImage
from app.auth import get_password_hash

def create_complete_seed():
    """Seed completo con todos los productos de tu archivo original"""

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        print("🌱 Iniciando seed completo...")

        # Usuarios
        users = [
            {"name": "Fernando Herrera", "email": "fernando@google.com", "password": "123456", "role": "admin"},
            {"name": "Melissa Flores", "email": "melissa@google.com", "password": "123456", "role": "user"}
        ]

        for user_data in users:
            if not db.query(User).filter(User.email == user_data["email"]).first():
                user = User(
                    name=user_data["name"],
                    email=user_data["email"],
                    password=get_password_hash(user_data["password"]),
                    role=user_data["role"]
                )
                db.add(user)

        db.commit()

        # Categorías
        categories_data = ["Shirts", "Pants", "Hoodies", "Hats"]
        categories_map = {}

        for cat_name in categories_data:
            category = Category(name=cat_name)
            db.add(category)
            db.flush()
            categories_map[cat_name.lower()] = category.id

        db.commit()

        # Todos los productos de tu seed (agregar más según necesites)
        all_products = [
            # Agrega aquí todos los productos de tu initialData
            # Solo pongo algunos de ejemplo
            {
                "description": "Introducing the Tesla Chill Collection. The Men's Chill Crew Neck Sweatshirt has a premium, heavyweight exterior and soft fleece interior for comfort in any season.",
                "images": ['1740176-00-A_0_2000.jpg', '1740176-00-A_1.jpg'],
                "inStock": 7,
                "price": 75,
                "sizes": ['XS', 'S', 'M', 'L', 'XL', 'XXL'],
                "slug": "mens_chill_crew_neck_sweatshirt",
                "tags": ['sweatshirt'],
                "title": "Men's Chill Crew Neck Sweatshirt",
                "type": 'shirts',
                "gender": 'men'
            },
            # ... agregar todos los demás productos
        ]

        type_to_category = {
            'shirts': 'Shirts',
            'pants': 'Pants',
            'hoodies': 'Hoodies',
            'hats': 'Hats'
        }

        for product_data in all_products:
            if not db.query(Product).filter(Product.slug == product_data["slug"]).first():
                category_name = type_to_category.get(product_data["type"])
                category_id = categories_map.get(category_name.lower()) if category_name else None

                if category_id:
                    product = Product(
                        title=product_data["title"],
                        description=product_data["description"],
                        price=product_data["price"],
                        in_stock=product_data["inStock"],
                        sizes=product_data["sizes"],
                        slug=product_data["slug"],
                        tags=product_data["tags"],
                        gender=product_data["gender"],
                        category_id=category_id
                    )
                    db.add(product)
                    db.flush()

                    for img_url in product_data["images"]:
                        db.add(ProductImage(url=img_url, product_id=product.id))

        db.commit()
        print("🎉 Seed completo terminado!")

    except Exception as e:
        db.rollback()
        print(f"❌ Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    create_complete_seed()