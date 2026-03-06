"""
Conexão SQLite com SQLAlchemy para o MVP IT-NEXUS Lite.
Banco embutido em arquivo local — zero dependência de servidor externo.
"""
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# SQLite: arquivo sempre na pasta backend (independente de onde o processo é iniciado)
_db_path = Path(__file__).resolve().parent / "it_nexus.db"
SQLALCHEMY_DATABASE_URL = f"sqlite:///{_db_path}"

# check_same_thread=False é necessário para FastAPI (múltiplas requisições no mesmo processo)
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=False,  # True para ver SQL no console (debug)
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """Dependência FastAPI: fornece uma sessão por requisição e fecha ao finalizar."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Cria todas as tabelas no banco (idempotente). Chamado no startup do main.py."""
    Base.metadata.create_all(bind=engine)
