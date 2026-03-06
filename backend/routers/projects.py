"""
CRUD de Projetos e Tarefas (Kanban). Rotas protegidas por JWT.
Isolamento por setor: não-MASTER só acessa projetos do próprio setor.
"""
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.user import User, SectorEnum
from backend.models.project import Project, Task, TaskStatusEnum, PriorityEnum
from backend.core.deps import CurrentUser

router = APIRouter(tags=["Projects"])


# --- Schemas ---

class ProjectCreate(BaseModel):
    name: str
    description: str | None = None
    sector: SectorEnum


class ProjectOut(BaseModel):
    id: int
    name: str
    description: str | None
    sector: SectorEnum

    class Config:
        from_attributes = True


class TaskCreate(BaseModel):
    title: str
    description: str | None = None
    status: TaskStatusEnum = TaskStatusEnum.TODO
    priority: PriorityEnum = PriorityEnum.MEDIUM
    story_points: int | None = None
    assignee_id: int | None = None


class TaskOut(BaseModel):
    id: int
    project_id: int
    title: str
    description: str | None
    status: TaskStatusEnum
    priority: PriorityEnum
    story_points: int | None
    assignee_id: int | None

    class Config:
        from_attributes = True


class TaskStatusUpdate(BaseModel):
    status: TaskStatusEnum


def _can_access_project(user: User, project: Project) -> bool:
    """MASTER acessa tudo; demais só projetos do próprio setor."""
    if user.is_master:
        return True
    return user.sector == project.sector


def _filter_projects_by_sector(query, user: User):
    if user.is_master:
        return query
    return query.filter(Project.sector == user.sector)


# --- Rotas Projetos ---

@router.post("/", response_model=ProjectOut)
def create_project(
    body: ProjectCreate,
    db: Annotated[Session, Depends(get_db)],
    current_user: CurrentUser,
):
    """Cria projeto. Não-MASTER só pode criar projetos do próprio setor."""
    if not current_user.is_master and body.sector != current_user.sector:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Só é permitido criar projetos do seu setor",
        )
    project = Project(
        name=body.name,
        description=body.description,
        sector=body.sector,
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


@router.get("/", response_model=list[ProjectOut])
def list_projects(
    db: Annotated[Session, Depends(get_db)],
    current_user: CurrentUser,
    sector: Annotated[SectorEnum | None, Query(description="Filtrar por setor")] = None,
):
    """Lista projetos. Não-MASTER vê apenas do próprio setor. Filtro opcional por sector."""
    query = db.query(Project)
    query = _filter_projects_by_sector(query, current_user)
    if sector is not None:
        query = query.filter(Project.sector == sector)
    projects = query.order_by(Project.id).all()
    return projects


# --- Rotas Tarefas (dentro de um projeto) ---

@router.post("/{project_id}/tasks", response_model=TaskOut)
def create_task(
    project_id: int,
    body: TaskCreate,
  db: Annotated[Session, Depends(get_db)],
    current_user: CurrentUser,
):
    """Cria tarefa no projeto. Só em projetos do próprio setor (ou MASTER)."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Projeto não encontrado")
    if not _can_access_project(current_user, project):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Projeto não encontrado")
    if body.assignee_id is not None:
        assignee = db.query(User).filter(User.id == body.assignee_id).first()
        if not assignee:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Assignee não encontrado")
    task = Task(
        project_id=project_id,
        title=body.title,
        description=body.description,
        status=body.status,
        priority=body.priority,
        story_points=body.story_points,
        assignee_id=body.assignee_id,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@router.get("/{project_id}/tasks", response_model=list[TaskOut])
def list_tasks(
    project_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: CurrentUser,
    status: Annotated[TaskStatusEnum | None, Query(description="Filtrar por status")] = None,
    assignee_id: Annotated[int | None, Query(description="Filtrar por responsável")] = None,
):
    """Lista tarefas do projeto. Filtros opcionais: status, assignee_id."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Projeto não encontrado")
    if not _can_access_project(current_user, project):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Projeto não encontrado")
    query = db.query(Task).filter(Task.project_id == project_id)
    if status is not None:
        query = query.filter(Task.status == status)
    if assignee_id is not None:
        query = query.filter(Task.assignee_id == assignee_id)
    tasks = query.order_by(Task.id).all()
    return tasks


# Router para rotas em /tasks (ex.: atualizar status do card no Kanban)
task_router = APIRouter(tags=["Projects"])


@task_router.put("/{task_id}/status", response_model=TaskOut)
def update_task_status(
    task_id: int,
    body: TaskStatusUpdate,
    db: Annotated[Session, Depends(get_db)],
    current_user: CurrentUser,
):
    """Atualiza apenas o status da tarefa (ex.: arrastar card no Kanban)."""
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tarefa não encontrada")
    if not _can_access_project(current_user, task.project):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tarefa não encontrada")
    task.status = body.status
    db.commit()
    db.refresh(task)
    return task
