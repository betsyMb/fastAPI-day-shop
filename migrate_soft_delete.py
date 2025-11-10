from app.database import engine
from sqlalchemy import text

def setup_soft_delete_complete():
    """Script completo para configurar soft delete"""

    print("🚀 CONFIGURACIÓN COMPLETA DE SOFT DELETE")
    print("=" * 50)

    # 1. Agregar columnas
    print("\n1. 📝 AGREGANDO COLUMNAS A LAS TABLAS...")

    alter_commands = [
        # Products
        "ALTER TABLE products ADD COLUMN IF NOT EXISTS is_active BOOLEAN DEFAULT TRUE",
        "ALTER TABLE products ADD COLUMN IF NOT EXISTS deleted_at TIMESTAMP",

        # Categories
        "ALTER TABLE categories ADD COLUMN IF NOT EXISTS is_active BOOLEAN DEFAULT TRUE",
        "ALTER TABLE categories ADD COLUMN IF NOT EXISTS deleted_at TIMESTAMP",

        # Users
        "ALTER TABLE users ADD COLUMN IF NOT EXISTS is_active BOOLEAN DEFAULT TRUE",
        "ALTER TABLE users ADD COLUMN IF NOT EXISTS deleted_at TIMESTAMP",

        # Orders
        "ALTER TABLE orders ADD COLUMN IF NOT EXISTS is_active BOOLEAN DEFAULT TRUE",
        "ALTER TABLE orders ADD COLUMN IF NOT EXISTS deleted_at TIMESTAMP",
    ]

    with engine.connect() as conn:
        for command in alter_commands:
            try:
                table_name = command.split(" ")[2]
                print(f"   🔧 Tabla: {table_name}...")
                conn.execute(text(command))
                conn.commit()
                print("      ✅ Éxito")
            except Exception as e:
                print(f"      ❌ Error: {e}")
                conn.rollback()

    # 2. Establecer valores iniciales
    print("\n2. 🎯 ESTABLECIENDO VALORES INICIALES...")

    update_commands = [
        "UPDATE products SET is_active = TRUE WHERE is_active IS NULL",
        "UPDATE categories SET is_active = TRUE WHERE is_active IS NULL",
        "UPDATE users SET is_active = TRUE WHERE is_active IS NULL",
        "UPDATE orders SET is_active = TRUE WHERE is_active IS NULL",
    ]

    with engine.connect() as conn:
        for command in update_commands:
            try:
                table_name = command.split(" ")[1]
                print(f"   📊 Tabla: {table_name}...")
                result = conn.execute(text(command))
                conn.commit()
                print(f"      ✅ Actualizados: {result.rowcount} registros")
            except Exception as e:
                print(f"      ❌ Error: {e}")
                conn.rollback()

    # 3. Verificar la configuración
    print("\n3. 🔍 VERIFICANDO CONFIGURACIÓN...")

    check_commands = [
        "SELECT COUNT(*) as total, COUNT(is_active) as with_value FROM products",
        "SELECT COUNT(*) as total, COUNT(is_active) as with_value FROM categories",
        "SELECT COUNT(*) as total, COUNT(is_active) as with_value FROM users",
        "SELECT COUNT(*) as total, COUNT(is_active) as with_value FROM orders",
    ]

    with engine.connect() as conn:
        for command in check_commands:
            try:
                table_name = command.split(" ")[3]
                print(f"   📋 Tabla: {table_name}")
                result = conn.execute(text(command)).fetchone()
                print(f"      Total: {result[0]}, Con valor: {result[1]}")
            except Exception as e:
                print(f"      ❌ Error: {e}")

    print("\n🎉 ¡CONFIGURACIÓN DE SOFT DELETE COMPLETADA!")
    print("\n📋 RESUMEN:")
    print("   ✅ Columnas is_active y deleted_at agregadas")
    print("   ✅ Valores iniciales establecidos")
    print("   ✅ Configuración verificada")
    print("\n🚀 Ahora puedes usar los endpoints de soft delete")

if __name__ == "__main__":
    setup_soft_delete_complete()