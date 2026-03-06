"""
Modelo de Usuário e RBAC (MASTER + setores NOC, DEV, ERP, ATENDIMENTO).
Adaptado para SQLite: tipos nativos (Integer, String, Boolean, DateTime).
"""
import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum as SQLEnum, ForeignKey
from sqlalchemy.orm import relationship

from backend.database import Base


class RoleEnum(str, enum.Enum):
    """Cargo do usuário. MASTER é o único que pode criar outros usuários."""
    MASTER = "MASTER"
    GESTOR = "GESTOR"      # Admin da zona/setor
    COLABORADOR = "COLABORADOR"  # Leitura/escrita limitadas


class SectorEnum(str, enum.Enum):
    """Setor (tag de isolamento). Define quais rotas/telas o usuário pode acessar."""
    NOC = "NOC"
    DEV = "DEV"
    ERP = "ERP"
    ATENDIMENTO = "ATENDIMENTO"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(SQLEnum(RoleEnum), nullable=False, default=RoleEnum.COLABORADOR)
    sector = Column(SQLEnum(SectorEnum), nullable=True)  # NULL para MASTER (acesso total)
    active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # MASTER que criou (opcional)

    # Relação opcional: quem criou este usuário
    created_by = relationship("User", remote_side=[id], backref="created_users")

    def __repr__(self):
        return f"<User(id={self.id}, email={self.email}, role={self.role}, sector={self.sector})>"

    @property
    def is_master(self) -> bool:
        return self.role == RoleEnum.MASTER

    def can_access_sector(self, sector: SectorEnum) -> bool:
        """MASTER acessa tudo; demais só o próprio setor."""
        if self.is_master:
            return True
        return self.sector == sector
