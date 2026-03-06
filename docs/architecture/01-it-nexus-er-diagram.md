# IT-NEXUS — Diagrama Entidade-Relacionamento (ER)

Documento de modelagem da Fase 1. Foco em **RBAC**, **Estoque/Ativos** e **Infraestrutura (VMs/Servidores)**, com suporte aos demais módulos (Projetos, Chat, Help Desk, DevOps).

---

## Diagrama ER (Mermaid)

```mermaid
erDiagram
    %% ========== RBAC & AUTENTICAÇÃO ==========
    Sector {
        uuid id PK
        varchar name
        varchar slug UK "NOC, DEV, ERP, ATENDIMENTO"
        timestamptz created_at
        timestamptz updated_at
    }

    Role {
        uuid id PK
        varchar name "GESTOR, COLABORADOR"
        varchar description
        timestamptz created_at
    }

    "User" {
        uuid id PK
        varchar email UK
        varchar password_hash
        uuid role_id FK
        uuid sector_id FK
        uuid created_by_id FK "MASTER que criou"
        boolean active
        timestamptz last_login_at
        timestamptz created_at
        timestamptz updated_at
    }

    RefreshToken {
        uuid id PK
        uuid user_id FK
        varchar token_hash
        timestamptz expires_at
        timestamptz revoked_at
        timestamptz created_at
    }

    RoutePermission {
        uuid id PK
        uuid sector_id FK
        varchar route_pattern "ex: /api/erp/*"
        boolean allowed
        timestamptz created_at
    }

    %% ========== ESTOQUE E ATIVOS DE REDE ==========
    AssetStatus {
        varchar code PK "EM_USO, ESTOQUE, MANUTENCAO"
        varchar label
    }

    Asset {
        uuid id PK
        varchar internal_id UK "Patrimônio"
        varchar external_id "MAC, Serial Number"
        varchar model
        varchar manufacturer
        varchar status_code FK
        uuid sector_id FK
        text notes
        timestamptz created_at
        timestamptz updated_at
    }

    %% ========== INFRAESTRUTURA (PROXMOX / DATA CENTER) ==========
    HostType {
        varchar code PK "PHYSICAL, VM, CONTAINER"
        varchar label
    }

    Host {
        uuid id PK
        varchar hostname UK "identificador único"
        varchar type_code FK
        inet ip_management
        int vcpu
        int ram_mb
        bigint storage_gb
        varchar os
        text purpose
        uuid sector_id FK
        uuid parent_host_id FK "VM/Container pertence a um host físico"
        timestamptz created_at
        timestamptz updated_at
    }

    %% ========== PROJETOS (IT-AGILE) ==========
    Project {
        uuid id PK
        varchar name
        uuid sector_id FK
        text description
        timestamptz created_at
        timestamptz updated_at
    }

    Priority {
        varchar code PK "BAIXA, MEDIA, ALTA, CRITICA"
        varchar label
        int sort_order
    }

    Task {
        uuid id PK
        uuid project_id FK
        varchar title
        text description
        varchar priority_code FK "referência a Priority"
        int story_points
        int estimated_hours
        varchar status "BACKLOG, TODO, IN_PROGRESS, DONE"
        int position "ordem no Kanban"
        uuid created_by_id FK
        timestamptz created_at
        timestamptz updated_at
    }

    TaskAssignment {
        uuid task_id FK
        uuid user_id FK
        timestamptz assigned_at
    }

    %% ========== CHAT (AUDIT TRAIL - IMUTÁVEL) ==========
    Channel {
        uuid id PK
        uuid sector_id FK
        varchar name
        timestamptz created_at
    }

    Message {
        uuid id PK
        uuid channel_id FK
        uuid user_id FK
        text content
        timestamptz created_at "IMUTÁVEL - sem updated_at"
    }

    %% ========== HELP DESK ==========
    TicketCategory {
        varchar code PK
        varchar label
    }

    Ticket {
        uuid id PK
        uuid sector_id FK
        uuid opened_by_id FK
        varchar category_code FK
        varchar priority_code FK
        varchar status "ABERTO, EM_ATENDIMENTO, RESOLVIDO, FECHADO"
        timestamptz sla_due_at
        timestamptz closed_at
        text description
        timestamptz created_at
        timestamptz updated_at
    }

    %% ========== DEVOPS (LINKS E CREDENCIAIS) ==========
    UsefulLink {
        uuid id PK
        uuid sector_id FK
        varchar title
        varchar url
        text description
        timestamptz created_at
    }

    ApiCredential {
        uuid id PK
        uuid sector_id FK
        varchar name
        varchar encrypted_value "dados criptografados em repouso"
        varchar key_id "identificador da chave de criptografia"
        timestamptz created_at
        timestamptz updated_at
    }

    %% ========== RELACIONAMENTOS RBAC ==========
    Sector ||--o{ "User" : "pertence a"
    Role ||--o{ "User" : "tem"
    "User" ||--o{ RefreshToken : "possui"
    Sector ||--o{ RoutePermission : "define rotas"

    %% ========== RELACIONAMENTOS ESTOQUE ==========
    AssetStatus ||--o{ Asset : "status"
    Sector ||--o{ Asset : "responsável"

    %% ========== RELACIONAMENTOS INFRA ==========
    HostType ||--o{ Host : "tipo"
    Sector ||--o{ Host : "responsável"
    Host ||--o{ Host : "filho (VM/Container)"

    %% ========== RELACIONAMENTOS PROJETOS ==========
    Sector ||--o{ Project : "pertence a"
    Project ||--o{ Task : "contém"
    Priority ||--o{ Task : "prioridade"
    Task ||--o{ TaskAssignment : "atribuído a"
    "User" ||--o{ TaskAssignment : "atribuído"

    %% ========== RELACIONAMENTOS CHAT ==========
    Sector ||--o{ Channel : "canal do setor"
    Channel ||--o{ Message : "mensagens"
    "User" ||--o{ Message : "autor"

    %% ========== RELACIONAMENTOS HELP DESK ==========
    Sector ||--o{ Ticket : "setor"
    "User" ||--o{ Ticket : "aberto por"
    TicketCategory ||--o{ Ticket : "categoria"
    Priority ||--o{ Ticket : "prioridade (reuso)"

    %% ========== RELACIONAMENTOS DEVOPS ==========
    Sector ||--o{ UsefulLink : "setor"
    Sector ||--o{ ApiCredential : "setor"
```

---

## Observações de Modelagem

| Área | Decisão |
|------|--------|
| **RBAC** | `User.sector_id` + `RoutePermission(sector_id, route_pattern)` garantem isolamento por setor no backend. Frontend usa o mesmo conceito para renderização condicional. |
| **MASTER** | Usuário criado por `created_by_id` NULL ou role especial MASTER; apenas MASTER pode criar novos usuários. |
| **Chat** | `Message` não possui `updated_at` nem soft-delete; histórico é **imutável** para auditoria e compliance. |
| **Estoque** | `Asset.external_id` pode armazenar MAC ou Serial; busca full-text pode usar GIN/GiST em PostgreSQL. |
| **Infra** | `Host.parent_host_id` opcional para VMs/containers vinculados a um host físico. |
| **Credenciais** | `ApiCredential.encrypted_value` + `key_id` para criptografia em repouso (ex: envelope encryption com KMS ou chave por setor). |

---

## Índices Recomendados (PostgreSQL)

- `User(sector_id)`, `User(email)`, `RefreshToken(user_id, token_hash)`
- `Asset(internal_id)`, `Asset(sector_id, status_code)`, full-text em `Asset(model, manufacturer, external_id)`
- `Host(sector_id)`, `Host(type_code)`, `Message(channel_id, created_at)`
- `Task(project_id, status)`, `Ticket(sector_id, status)`

Este ER está pronto para ser convertido em migrations (ex: TypeORM, Prisma, EF Core ou SQL puro) na fase de codificação.
