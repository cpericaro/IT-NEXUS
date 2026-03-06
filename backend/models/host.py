"""
Modelo de Host (Data Center / VMs / Containers).
Tipos: PHYSICAL_SERVER, VIRTUAL_MACHINE, CONTAINER.
"""
import enum
from sqlalchemy import Column, Integer, String, Float, Enum as SQLEnum

from backend.database import Base
from backend.models.user import SectorEnum


class HostTypeEnum(str, enum.Enum):
    """Tipo do host."""
    PHYSICAL_SERVER = "PHYSICAL_SERVER"
    VIRTUAL_MACHINE = "VIRTUAL_MACHINE"
    CONTAINER = "CONTAINER"


class Host(Base):
    __tablename__ = "hosts"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    hostname = Column(String(128), unique=True, index=True, nullable=False)
    ip_address = Column(String(45), nullable=False)  # IPv4 ou IPv6
    host_type = Column(SQLEnum(HostTypeEnum), nullable=False)
    vcpu = Column(Integer, nullable=False)           # quantidade de cores
    ram_gb = Column(Float, nullable=False)           # memória RAM em GB
    storage_gb = Column(Float, nullable=False)       # armazenamento em GB
    os = Column(String(128), nullable=False)       # ex: Ubuntu 24.04, Debian 12
    purpose = Column(String(255), nullable=False)   # finalidade da máquina
    sector = Column(SQLEnum(SectorEnum), nullable=False)

    def __repr__(self):
        return f"<Host(id={self.id}, hostname={self.hostname}, type={self.host_type})>"
