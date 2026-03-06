"""
Modelo de Chat com histórico imutável (Audit Trail / Compliance).
Mensagens não possuem updated_at — são imutáveis após criação.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, Text, DateTime, Enum as SQLEnum, ForeignKey
from sqlalchemy.orm import relationship

from backend.database import Base
from backend.models.user import SectorEnum


class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    content = Column(Text, nullable=False)
    sender_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    target_sector = Column(SQLEnum(SectorEnum), nullable=True)  # NULL = mensagem global
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    # Sem updated_at: mensagens são imutáveis (compliance/auditoria).

    sender = relationship("User", backref="sent_messages", foreign_keys=[sender_id])

    def __repr__(self):
        return f"<Message(id={self.id}, sender_id={self.sender_id}, created_at={self.created_at})>"
