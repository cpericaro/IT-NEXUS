"""
Modelo de Projetos e Tarefas (Kanban/Trello).
Projects pertencem a um setor; Tasks pertencem a um Project e podem ter assignee (User).
"""
import enum
from sqlalchemy import Column, Integer, String, Text, Enum as SQLEnum, ForeignKey
from sqlalchemy.orm import relationship

from backend.database import Base
from backend.models.user import SectorEnum


class TaskStatusEnum(str, enum.Enum):
    """Status do card no Kanban."""
    TODO = "TODO"
    IN_PROGRESS = "IN_PROGRESS"
    REVIEW = "REVIEW"
    DONE = "DONE"


class PriorityEnum(str, enum.Enum):
    """Prioridade da tarefa."""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    sector = Column(SQLEnum(SectorEnum), nullable=False)

    tasks = relationship("Task", back_populates="project", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Project(id={self.id}, name={self.name}, sector={self.sector})>"


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(SQLEnum(TaskStatusEnum), nullable=False, default=TaskStatusEnum.TODO)
    priority = Column(SQLEnum(PriorityEnum), nullable=False, default=PriorityEnum.MEDIUM)
    story_points = Column(Integer, nullable=True)
    assignee_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    project = relationship("Project", back_populates="tasks")
    assignee = relationship("User", backref="assigned_tasks", foreign_keys=[assignee_id])

    def __repr__(self):
        return f"<Task(id={self.id}, title={self.title}, status={self.status})>"
