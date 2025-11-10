from app.database import engine
from app.models import Base

def create_tables():
    print("📦 Creando tablas en la base de datos...")
    try:
        Base.metadata.create_all(bind=engine)
        print("✅ ¡Todas las tablas creadas exitosamente!")

        # Verificar tablas creadas
        from sqlalchemy import inspect
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        print(f"📊 Tablas creadas: {len(tables)}")
        for table in tables:
            print(f"   - {table}")

    except Exception as e:
        print(f"❌ Error creando tablas: {e}")

if __name__ == "__main__":
    create_tables()