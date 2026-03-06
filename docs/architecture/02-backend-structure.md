# IT-NEXUS — Estrutura de Diretórios do Backend (Clean Architecture)

Estrutura recomendada para manter **Core** (regras de negócio) isolado de **interfaces** (Web, DB, mensageria).

---

## Princípio

- **Camada mais interna:** entidades e regras de negócio puras (sem dependências de framework ou DB).
- **Casos de uso:** orquestram entidades e definem portas (interfaces) para persistência e serviços externos.
- **Adaptadores:** implementam as portas (repositórios, APIs externas) e recebem os drivers (HTTP, CLI).

Nenhum arquivo em `core/` ou `application/` importa de `infrastructure/` ou `web/`.

---

## Árvore de Diretórios

```
backend/
├── src/
│   ├── core/                          # Domínio (entidades, value objects, exceções)
│   │   ├── domain/
│   │   │   ├── entities/
│   │   │   │   ├── user.entity.ts
│   │   │   │   ├── sector.entity.ts
│   │   │   │   ├── role.entity.ts
│   │   │   │   ├── asset.entity.ts
│   │   │   │   ├── host.entity.ts
│   │   │   │   ├── project.entity.ts
│   │   │   │   ├── task.entity.ts
│   │   │   │   ├── message.entity.ts
│   │   │   │   ├── ticket.entity.ts
│   │   │   │   └── ...
│   │   │   ├── value-objects/
│   │   │   │   ├── priority.vo.ts
│   │   │   │   └── ...
│   │   │   └── exceptions/
│   │   │       ├── domain.exception.ts
│   │   │       ├── unauthorized-sector.exception.ts
│   │   │       └── forbidden-route.exception.ts
│   │   └── index.ts
│   │
│   ├── application/                   # Casos de uso e portas (interfaces)
│   │   ├── ports/
│   │   │   ├── persistence/
│   │   │   │   ├── user.repository.port.ts
│   │   │   │   ├── asset.repository.port.ts
│   │   │   │   ├── host.repository.port.ts
│   │   │   │   ├── sector.repository.port.ts
│   │   │   │   └── ...
│   │   │   ├── security/
│   │   │   │   ├── token.service.port.ts
│   │   │   │   ├── password.hasher.port.ts
│   │   │   │   └── encryption.port.ts
│   │   │   └── messaging/
│   │   │       └── (futuro: eventos)
│   │   ├── use-cases/
│   │   │   ├── auth/
│   │   │   │   ├── login.use-case.ts
│   │   │   │   ├── refresh-token.use-case.ts
│   │   │   │   └── create-user-master.use-case.ts
│   │   │   ├── rbac/
│   │   │   │   ├── validate-route-access.use-case.ts
│   │   │   │   └── get-user-context.use-case.ts
│   │   │   ├── assets/
│   │   │   │   ├── create-asset.use-case.ts
│   │   │   │   ├── list-assets.use-case.ts
│   │   │   │   └── search-assets.use-case.ts
│   │   │   ├── hosts/
│   │   │   │   ├── create-host.use-case.ts
│   │   │   │   └── list-hosts.use-case.ts
│   │   │   ├── projects/
│   │   │   ├── chat/
│   │   │   ├── help-desk/
│   │   │   └── devops/
│   │   ├── dto/
│   │   │   ├── auth.dto.ts
│   │   │   ├── asset.dto.ts
│   │   │   └── ...
│   │   └── index.ts
│   │
│   ├── infrastructure/                # Adaptadores (implementações das portas)
│   │   ├── persistence/
│   │   │   ├── typeorm/               # ou prisma/, typeorm/, etc.
│   │   │   │   ├── entities/          # mapeamento ORM (espelho do domínio)
│   │   │   │   │   ├── user.orm-entity.ts
│   │   │   │   │   ├── asset.orm-entity.ts
│   │   │   │   │   └── ...
│   │   │   │   ├── migrations/
│   │   │   │   ├── repositories/
│   │   │   │   │   ├── user.repository.ts
│   │   │   │   │   ├── asset.repository.ts
│   │   │   │   │   └── ...
│   │   │   │   └── data-source.ts
│   │   │   └── index.ts
│   │   ├── security/
│   │   │   ├── argon2.hasher.ts
│   │   │   ├── jwt.token-service.ts
│   │   │   └── aes.encryption.ts      # credenciais em repouso
│   │   └── index.ts
│   │
│   ├── web/                           # Camada de entrada HTTP (driver)
│   │   ├── middleware/
│   │   │   ├── auth.middleware.ts
│   │   │   ├── sector-route-guard.middleware.ts  # valida RoutePermission
│   │   │   ├── validate-request.middleware.ts
│   │   │   └── csrf.middleware.ts
│   │   ├── controllers/               # ou nestjs: controllers/
│   │   │   ├── auth.controller.ts
│   │   │   ├── users.controller.ts
│   │   │   ├── assets.controller.ts
│   │   │   ├── hosts.controller.ts
│   │   │   ├── projects.controller.ts
│   │   │   ├── chat.controller.ts
│   │   │   ├── tickets.controller.ts
│   │   │   └── ...
│   │   ├── validators/                # schemas de entrada (Zod/Joi/class-validator)
│   │   │   ├── auth.validator.ts
│   │   │   ├── asset.validator.ts
│   │   │   └── ...
│   │   ├── openapi/                   # spec Swagger/OpenAPI
│   │   │   └── openapi.yaml
│   │   └── app.ts                     # bootstrap da API
│   │
│   ├── config/
│   │   ├── env.ts
│   │   └── database.ts
│   │
│   └── main.ts                        # entrypoint (injeção de dependências, start server)
│
├── tests/
│   ├── unit/
│   │   ├── core/
│   │   └── application/
│   ├── integration/
│   │   ├── api/
│   │   │   ├── auth.integration.spec.ts
│   │   │   ├── assets.integration.spec.ts
│   │   │   └── sector-isolation.integration.spec.ts
│   │   └── persistence/
│   └── fixtures/
│
├── package.json
├── tsconfig.json
├── .env.example
└── README.md
```

---

## Regras de Dependência

| De → Para | Permitido |
|-----------|-----------|
| `web/`    | `application/`, `infrastructure/`, `config/` |
| `infrastructure/` | `application/` (portas), `core/` (entidades) |
| `application/`    | `core/` apenas |
| `core/`           | Nenhuma outra camada do projeto |

---

## Isolamento por Setor (RBAC)

- **Middleware `sector-route-guard.middleware.ts`:** antes de cada rota, lê o setor do usuário (JWT) e consulta `RoutePermission` para o padrão da rota. Se o setor não tiver permissão, retorna `403 Forbidden`.
- **Use case `ValidateRouteAccess`:** pode ser chamado pelo middleware; implementação em `application/use-cases/rbac/`.
- **Repositório `RoutePermission`:** em `infrastructure/persistence/`, implementa a porta em `application/ports/persistence/`.

Nenhuma rota de ERP será acessível a usuários do NOC porque a permissão é checada no backend com base em `User.sector_id` + `RoutePermission(sector_id, route_pattern)`.

---

## Documentação de Endpoints

- Manter `web/openapi/openapi.yaml` (ou equivalente) atualizado para todos os endpoints REST.
- Gerar Swagger UI a partir desse arquivo (conforme regra do backend-expert-mode).

Esta estrutura está pronta para ser populada com código na próxima iteração (rotas REST).
