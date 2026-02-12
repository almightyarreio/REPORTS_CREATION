"""
Módulo de banco de dados - Configuração e CRUD
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os

# Define a base para todos os modelos
Base = declarative_base()

# Caminho do banco de dados SQLite
DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "app.db")

# Cria a pasta 'data' se não existir
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

# Cria a engine do SQLAlchemy
engine = create_engine(f"sqlite:///{DB_PATH}", echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """Inicializa todas as tabelas no banco de dados"""
    Base.metadata.create_all(bind=engine)


def get_session():
    """Fornece uma sessão do banco de dados"""
    return SessionLocal()
