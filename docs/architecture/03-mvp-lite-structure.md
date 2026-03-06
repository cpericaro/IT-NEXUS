# IT-NEXUS MVP Lite — Árvore de Arquivos

Estrutura pragmática do monolito (FastAPI + SQLite + Jinja2/Tailwind depois).

```
CursoWagnerIA/
├── backend/
│   ├── __init__.py
│   ├── main.py              # Ponto de entrada FastAPI; cria tabelas no startup
│   ├── database.py          # Engine SQLAlchemy + SQLite, get_db(), init_db()
│   ├── requirements.txt
│   ├── it_nexus.db          # (gerado) arquivo do banco SQLite
│   │
│   ├── core/                # Configurações de segurança, JWT, dependências
│   │   └── __init__.py
│   │
│   ├── models/              # Entidades do banco (SQLAlchemy)
│   │   ├── __init__.py
│   │   └── user.py          # User + RBAC (RoleEnum, SectorEnum)
│   │
│   ├── routers/             # Endpoints da API (APIRouter)
│   │   └── __init__.py
│   │
│   └── templates/           # HTML Jinja2 (frontend)
│       └── (arquivos .html)
│
├── docs/
│   └── architecture/
│       ├── 01-it-nexus-er-diagram.md
│       ├── 02-backend-structure.md
│       ├── 03-mvp-lite-structure.md
│       └── ADR-001-stack-backend-database.md
└── ...
```

## Como rodar

Na raiz do projeto (`CursoWagnerIA`):

```bash
pip install -r backend/requirements.txt
uvicorn backend.main:app --reload
```

Abrir: http://127.0.0.1:8000 e http://127.0.0.1:8000/docs
