"""
Chat com histórico imutável (Audit Trail). Apenas POST e GET — sem edição nem exclusão.
sender_id preenchido automaticamente pelo usuário logado.
"""
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.user import User, SectorEnum
from backend.models.chat import Message
from backend.core.deps import CurrentUser

router = APIRouter(tags=["Chat"])


# --- Schemas ---

class MessageCreate(BaseModel):
    content: str
    target_sector: SectorEnum | None = None  # None = mensagem global


class MessageOut(BaseModel):
    id: int
    content: str
    sender_id: int
    target_sector: SectorEnum | None
    created_at: str  # ISO format

    class Config:
        from_attributes = True


def _message_to_out(m: Message) -> dict:
    """Converte Message para resposta (created_at como string ISO)."""
    return MessageOut(
        id=m.id,
        content=m.content,
        sender_id=m.sender_id,
        target_sector=m.target_sector,
        created_at=m.created_at.isoformat() if m.created_at else "",
    )


def _user_can_send_to_sector(user: User, target_sector: SectorEnum | None) -> bool:
    """MASTER pode enviar para qualquer setor ou global; demais só global ou próprio setor."""
    if user.is_master:
        return True
    if target_sector is None:
        return True
    return user.sector == target_sector


# --- Rotas (apenas POST e GET — sem PUT/PATCH/DELETE) ---

@router.post("/messages", response_model=MessageOut)
def send_message(
    body: MessageCreate,
    db: Annotated[Session, Depends(get_db)],
    current_user: CurrentUser,
):
    """Envia mensagem. sender_id preenchido automaticamente com o usuário logado."""
    if not _user_can_send_to_sector(current_user, body.target_sector):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Só é permitido enviar para o seu setor ou mensagem global",
        )
    msg = Message(
        content=body.content,
        sender_id=current_user.id,
        target_sector=body.target_sector,
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return _message_to_out(msg)


@router.get("/messages", response_model=list[MessageOut])
def list_messages(
    db: Annotated[Session, Depends(get_db)],
    current_user: CurrentUser,
    target_sector: Annotated[
        SectorEnum | None,
        Query(description="Filtrar por setor de destino (ou global se não informado)"),
    ] = None,
):
    """Lista mensagens da mais antiga para a mais nova (ASC). Filtro opcional por target_sector."""
    query = db.query(Message).order_by(Message.created_at.asc())
    if not current_user.is_master:
        query = query.filter(
            (Message.target_sector.is_(None)) | (Message.target_sector == current_user.sector)
        )
    if target_sector is not None:
        query = query.filter(Message.target_sector == target_sector)
    messages = query.all()
    return [_message_to_out(m) for m in messages]
