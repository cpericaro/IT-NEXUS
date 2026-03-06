"""
CRUD de Ativos de Rede (Estoque). Rotas protegidas por JWT.
Filtros na listagem: external_id, status, asset_type.
Isolamento por setor: não-MASTER só acessa ativos do próprio setor.
"""
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.user import User, SectorEnum
from backend.models.asset import Asset, AssetTypeEnum, AssetStatusEnum
from backend.core.deps import CurrentUser

router = APIRouter(tags=["assets"])


# --- Schemas ---

class AssetCreate(BaseModel):
    internal_id: str | None = None
    external_id: str
    asset_type: AssetTypeEnum
    model: str
    manufacturer: str
    status: AssetStatusEnum
    sector: SectorEnum


class AssetUpdate(BaseModel):
    internal_id: str | None = None
    external_id: str | None = None
    asset_type: AssetTypeEnum | None = None
    model: str | None = None
    manufacturer: str | None = None
    status: AssetStatusEnum | None = None
    sector: SectorEnum | None = None


class AssetOut(BaseModel):
    id: int
    internal_id: str | None
    external_id: str
    asset_type: AssetTypeEnum
    model: str
    manufacturer: str
    status: AssetStatusEnum
    sector: SectorEnum

    class Config:
        from_attributes = True


def _can_access_asset(user: User, asset: Asset) -> bool:
    """MASTER acessa tudo; demais só ativos do próprio setor."""
    if user.is_master:
        return True
    return user.sector == asset.sector


def _filter_by_sector(query, user: User):
    """Restringe a query ao setor do usuário quando não for MASTER."""
    if user.is_master:
        return query
    return query.filter(Asset.sector == user.sector)


# --- Rotas ---

@router.post("/", response_model=AssetOut)
def create_asset(
    body: AssetCreate,
    db: Annotated[Session, Depends(get_db)],
    current_user: CurrentUser,
):
    """Cria novo ativo. Não-MASTER só pode criar ativos do próprio setor."""
    if not current_user.is_master and body.sector != current_user.sector:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Só é permitido criar ativos do seu setor",
        )
    if db.query(Asset).filter(Asset.external_id == body.external_id).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Já existe ativo com este external_id (MAC/Serial)",
        )
    asset = Asset(
        internal_id=body.internal_id,
        external_id=body.external_id,
        asset_type=body.asset_type,
        model=body.model,
        manufacturer=body.manufacturer,
        status=body.status,
        sector=body.sector,
    )
    db.add(asset)
    db.commit()
    db.refresh(asset)
    return asset


@router.get("/", response_model=list[AssetOut])
def list_assets(
    db: Annotated[Session, Depends(get_db)],
    current_user: CurrentUser,
    external_id: Annotated[str | None, Query(description="Filtrar por MAC/Serial")] = None,
    status: Annotated[AssetStatusEnum | None, Query(description="Filtrar por status")] = None,
    asset_type: Annotated[AssetTypeEnum | None, Query(description="Filtrar por tipo")] = None,
):
    """Lista ativos com filtros opcionais. Não-MASTER vê apenas ativos do próprio setor."""
    query = db.query(Asset)
    query = _filter_by_sector(query, current_user)
    if external_id is not None:
        query = query.filter(Asset.external_id.ilike(f"%{external_id}%"))
    if status is not None:
        query = query.filter(Asset.status == status)
    if asset_type is not None:
        query = query.filter(Asset.asset_type == asset_type)
    assets = query.order_by(Asset.id).all()
    return assets


@router.get("/{asset_id}", response_model=AssetOut)
def get_asset(
    asset_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: CurrentUser,
):
    """Busca ativo por ID. Não-MASTER só acessa ativos do próprio setor."""
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ativo não encontrado")
    if not _can_access_asset(current_user, asset):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ativo não encontrado")
    return asset


@router.put("/{asset_id}", response_model=AssetOut)
def update_asset(
    asset_id: int,
    body: AssetUpdate,
    db: Annotated[Session, Depends(get_db)],
    current_user: CurrentUser,
):
    """Atualiza ativo. Não-MASTER só pode alterar ativos do próprio setor."""
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ativo não encontrado")
    if not _can_access_asset(current_user, asset):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Sem permissão para este ativo")
    data = body.model_dump(exclude_unset=True)
    if "external_id" in data and data["external_id"] != asset.external_id:
        if db.query(Asset).filter(Asset.external_id == data["external_id"]).first():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Já existe ativo com este external_id",
            )
    if not current_user.is_master and "sector" in data and data["sector"] != current_user.sector:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Não é permitido alterar o setor do ativo",
        )
    for key, value in data.items():
        setattr(asset, key, value)
    db.commit()
    db.refresh(asset)
    return asset


@router.delete("/{asset_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_asset(
    asset_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: CurrentUser,
):
    """Remove ativo. Não-MASTER só pode deletar ativos do próprio setor."""
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ativo não encontrado")
    if not _can_access_asset(current_user, asset):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Sem permissão para este ativo")
    db.delete(asset)
    db.commit()
