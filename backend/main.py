"""
IT-NEXUS MVP Lite — Ponto de entrada FastAPI.
Backend 100% local: Python + FastAPI + SQLite.
SPA: / serve o frontend (Jinja2); /static para assets; API em /auth, /assets, etc.
"""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from backend.database import init_db, get_db
from backend.models.user import User  # noqa: F401
from backend.models.asset import Asset  # noqa: F401
from backend.models.host import Host  # noqa: F401
from backend.models.project import Project, Task  # noqa: F401
from backend.models.chat import Message  # noqa: F401 — tabelas criadas no startup


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Inicializa o banco ao subir e libera recursos ao descer."""
    init_db()
    yield
    # Opcional: encerrar engine se necessário
    # from backend.database import engine
    # engine.dispose()


# Raiz do projeto (pasta acima de backend/) para templates e static
BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"
TEMPLATES_DIR = BASE_DIR / "templates"

# Garante que os diretórios existam (evita RuntimeError ao montar)
STATIC_DIR.mkdir(parents=True, exist_ok=True)
TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)

templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

app = FastAPI(
    title="IT-NEXUS MVP Lite",
    description="Portal corporativo de TI — backend local FastAPI + SQLite",
    version="0.1.0",
    lifespan=lifespan,
)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/")
def root(request: Request):
    """SPA: serve o index.html (login/dashboard)."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/health")
def health():
    return {"status": "ok"}


from backend.routers import auth, assets, hosts, projects, chat
app.include_router(auth.router, prefix="/auth")
app.include_router(assets.router, prefix="/assets")
app.include_router(hosts.router, prefix="/hosts")
app.include_router(projects.router, prefix="/projects")
app.include_router(projects.task_router, prefix="/tasks")
app.include_router(chat.router, prefix="/chat")
