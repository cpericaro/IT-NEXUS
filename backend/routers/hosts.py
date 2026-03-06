"""
CRUD de Hosts (Data Center / VMs / Containers). Rotas protegidas por JWT.
Filtros na listagem: hostname, ip_address, host_type.
Isolamento por setor: não-MASTER só acessa hosts do próprio setor.
"""
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.user import User, SectorEnum
from backend.models.host import Host, HostTypeEnum
from backend.core.deps import CurrentUser

router = APIRouter(tags=["hosts"])


# --- Schemas ---

class HostCreate(BaseModel):
    hostname: str
    ip_address: str
    host_type: HostTypeEnum
    vcpu: int
    ram_gb: float
    storage_gb: float
    os: str
    purpose: str
    sector: SectorEnum


class HostUpdate(BaseModel):
    hostname: str | None = None
    ip_address: str | None = None
    host_type: HostTypeEnum | None = None
    vcpu: int | None = None
    ram_gb: float | None = None
    storage_gb: float | None = None
    os: str | None = None
    purpose: str | None = None
    sector: SectorEnum | None = None


class HostOut(BaseModel):
    id: int
    hostname: str
    ip_address: str
    host_type: HostTypeEnum
    vcpu: int
    ram_gb: float
    storage_gb: float
    os: str
    purpose: str
    sector: SectorEnum

    class Config:
        from_attributes = True


def _can_access_host(user: User, host: Host) -> bool:
    """MASTER acessa tudo; demais só hosts do próprio setor."""
    if user.is_master:
        return True
    return user.sector == host.sector


def _filter_by_sector(query, user: User):
    """Restringe a query ao setor do usuário quando não for MASTER."""
    if user.is_master:
        return query
    return query.filter(Host.sector == user.sector)


# --- Rotas ---

@router.post("/", response_model=HostOut)
def create_host(
    body: HostCreate,
    db: Annotated[Session, Depends(get_db)],
    current_user: CurrentUser,
):
    """Cria novo host. Não-MASTER só pode criar hosts do próprio setor."""
    if not current_user.is_master and body.sector != current_user.sector:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Só é permitido criar hosts do seu setor",
        )
    if db.query(Host).filter(Host.hostname == body.hostname).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Já existe host com este hostname",
        )
    host = Host(
        hostname=body.hostname,
        ip_address=body.ip_address,
        host_type=body.host_type,
        vcpu=body.vcpu,
        ram_gb=body.ram_gb,
        storage_gb=body.storage_gb,
        os=body.os,
        purpose=body.purpose,
        sector=body.sector,
    )
    db.add(host)
    db.commit()
    db.refresh(host)
    return host


@router.get("/", response_model=list[HostOut])
def list_hosts(
    db: Annotated[Session, Depends(get_db)],
    current_user: CurrentUser,
    hostname: Annotated[str | None, Query(description="Filtrar por hostname (parcial)")] = None,
    ip_address: Annotated[str | None, Query(description="Filtrar por IP (parcial)")] = None,
    host_type: Annotated[HostTypeEnum | None, Query(description="Filtrar por tipo")] = None,
):
    """Lista hosts com filtros opcionais. Não-MASTER vê apenas hosts do próprio setor."""
    query = db.query(Host)
    query = _filter_by_sector(query, current_user)
    if hostname is not None:
        query = query.filter(Host.hostname.ilike(f"%{hostname}%"))
    if ip_address is not None:
        query = query.filter(Host.ip_address.ilike(f"%{ip_address}%"))
    if host_type is not None:
        query = query.filter(Host.host_type == host_type)
    hosts = query.order_by(Host.id).all()
    return hosts


@router.get("/{host_id}", response_model=HostOut)
def get_host(
    host_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: CurrentUser,
):
    """Busca host por ID. Não-MASTER só acessa hosts do próprio setor."""
    host = db.query(Host).filter(Host.id == host_id).first()
    if not host:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Host não encontrado")
    if not _can_access_host(current_user, host):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Host não encontrado")
    return host


@router.put("/{host_id}", response_model=HostOut)
def update_host(
    host_id: int,
    body: HostUpdate,
    db: Annotated[Session, Depends(get_db)],
    current_user: CurrentUser,
):
    """Atualiza host. Não-MASTER só pode alterar hosts do próprio setor."""
    host = db.query(Host).filter(Host.id == host_id).first()
    if not host:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Host não encontrado")
    if not _can_access_host(current_user, host):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Sem permissão para este host")
    data = body.model_dump(exclude_unset=True)
    if "hostname" in data and data["hostname"] != host.hostname:
        if db.query(Host).filter(Host.hostname == data["hostname"]).first():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Já existe host com este hostname",
            )
    if not current_user.is_master and "sector" in data and data["sector"] != current_user.sector:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Não é permitido alterar o setor do host",
        )
    for key, value in data.items():
        setattr(host, key, value)
    db.commit()
    db.refresh(host)
    return host


@router.delete("/{host_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_host(
    host_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: CurrentUser,
):
    """Remove host. Não-MASTER só pode deletar hosts do próprio setor."""
    host = db.query(Host).filter(Host.id == host_id).first()
    if not host:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Host não encontrado")
    if not _can_access_host(current_user, host):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Sem permissão para este host")
    db.delete(host)
    db.commit()
