from fastapi import FastAPI
from app.database import engine
from app.models import Base
from app.routes import products, categories, users, orders
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# Crear tablas
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Teslo Shop API",
    description="API para sistema e-commerce universitario",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir rutas
app.include_router(products.router)
app.include_router(categories.router)
app.include_router(users.router)
app.include_router(orders.router)

# Montar directorio de archivos estáticos
app.mount("/static", StaticFiles(directory="uploads"), name="static")

@app.get("/")
def read_root():
    return {"message": "Bienvenido a Teslo Shop API"}

# ✅ AGREGAR ESTO PARA EJECUTAR EL SERVIDOR
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",  # Escuchar en todas las interfaces
        port=8000,
        reload=True      # Recargar automáticamente en cambios
    )