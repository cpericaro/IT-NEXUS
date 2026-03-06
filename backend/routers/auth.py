"""
Rotas de autenticação: registro (MASTER ou primeiro usuário) e login (JWT).
"""
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.user import User, RoleEnum, SectorEnum
from backend.core.security import (
    hash_password,
    verify_password,
    create_access_token,
)
from backend.core.deps import get_current_user_optional

router = APIRouter(tags=["auth"])


# --- Schemas ---

class RegisterIn(BaseModel):
    email: EmailStr
    password: str
    role: RoleEnum | None = RoleEnum.COLABORADOR
    sector: SectorEnum | None = None


class RegisterOut(BaseModel):
    id: int
    email: str
    role: RoleEnum
    sector: SectorEnum | None

    class Config:
        from_attributes = True


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: RegisterOut


# --- Rotas ---

@router.post("/register", response_model=RegisterOut)
def register(
    body: RegisterIn,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_current_user_optional),
):
    """
    Cria usuário: se não existir nenhum, cria o MASTER; senão só MASTER pode criar.
    """
    existing = db.query(User).first()
    if existing is None:
        # Primeiro usuário = MASTER (ignora role/sector do body)
        if db.query(User).filter(User.email == body.email).first():
            raise HTTPException(status_code=400, detail="Email já cadastrado")
        user = User(
            email=body.email,
            password_hash=hash_password(body.password),
            role=RoleEnum.MASTER,
            sector=None,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    # Já existe usuário: só MASTER pode registrar
    if current_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Autenticação necessária para criar usuários",
        )
    if not current_user.is_master:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Apenas MASTER pode criar novos usuários",
        )
    if db.query(User).filter(User.email == body.email).first():
        raise HTTPException(status_code=400, detail="Email já cadastrado")
    # MASTER define role e sector do novo usuário
    role = body.role or RoleEnum.COLABORADOR
    sector = body.sector
    if role == RoleEnum.MASTER:
        sector = None
    user = User(
        email=body.email,
        password_hash=hash_password(body.password),
        role=role,
        sector=sector,
        created_by_id=current_user.id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=TokenOut)
def login(body: LoginIn, db: Session = Depends(get_db)):
    """Autentica com email e senha; retorna JWT e dados do usuário (inclui setor)."""
    user = db.query(User).filter(User.email == body.email).first()
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou senha incorretos",
        )
    if not user.active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Usuário inativo")
    token = create_access_token(
        subject=user.id,
        email=user.email,
        role=user.role.value,
        sector=user.sector.value if user.sector else None,
    )
    return TokenOut(
        access_token=token,
        user=RegisterOut(
            id=user.id,
            email=user.email,
            role=user.role,
            sector=user.sector,
        ),
    )