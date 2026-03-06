"""
Modelo de Ativo de Rede (Estoque).
Tipos: SWITCH, ACCESS_POINT, ROUTER, SERVER. Status: IN_USE, STOCK, MAINTENANCE.
"""
import enum
from sqlalchemy import Column, Integer, String, Enum as SQLEnum

from backend.database import Base
from backend.models.user import SectorEnum


class AssetTypeEnum(str, enum.Enum):
    """Tipo do ativo de rede."""
    SWITCH = "SWITCH"
    ACCESS_POINT = "ACCESS_POINT"
    ROUTER = "ROUTER"
    SERVER = "SERVER"


class AssetStatusEnum(str, enum.Enum):
    """Status do ativo no estoque."""
    IN_USE = "IN_USE"
    STOCK = "STOCK"
    MAINTENANCE = "MAINTENANCE"


class Asset(Base):
    __tablename__ = "assets"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    internal_id = Column(String(64), nullable=True)   # Patrimônio
    external_id = Column(String(128), unique=True, index=True, nullable=False)  # MAC ou Serial
    asset_type = Column(SQLEnum(AssetTypeEnum), nullable=False)
    model = Column(String(128), nullable=False)
    manufacturer = Column(String(128), nullable=False)
    status = Column(SQLEnum(AssetStatusEnum), nullable=False)
    sector = Column(SQLEnum(SectorEnum), nullable=False)

    def __repr__(self):
        return f"<Asset(id={self.id}, external_id={self.external_id}, type={self.asset_type})>"
