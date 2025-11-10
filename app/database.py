from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session as SessionBase
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost/dbname")

engine = create_engine(DATABASE_URL)

class SoftDeleteSession(SessionBase):
    """Session personalizada que filtra automáticamente registros eliminados"""

    def query(self, *entities, **kwargs):
        query = super().query(*entities, **kwargs)

        # Filtrar automáticamente registros no eliminados
        for entity in entities:
            if hasattr(entity, 'is_active'):
                query = query.filter(entity.is_active == True)

        return query

# SessionLocal con soft delete automático
SessionLocal = sessionmaker(
    class_=SoftDeleteSession,
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()