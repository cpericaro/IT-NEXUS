"""
Modelos SQLAlchemy (entidades do banco) — MVP IT-NEXUS Lite.
"""
from backend.models.user import User, RoleEnum, SectorEnum  # noqa: F401

__all__ = ["User", "RoleEnum", "SectorEnum"]
