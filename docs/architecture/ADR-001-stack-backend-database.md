# ADR-001 — Stack de Backend e Banco de Dados (IT-NEXUS)

**Status:** Proposto  
**Data:** 2025-03-04  
**Contexto:** Portal Corporativo de TI (IT-NEXUS) — Fase 1, modelagem e definição de stack.

---

## Problema

É necessário definir uma stack única de backend e banco de dados para o IT-NEXUS que atenda a:

- **Clean Architecture** com isolamento claro entre Core, Application e Infrastructure.
- **Segurança** aderente ao OWASP: JWT + refresh tokens, RBAC por setor (NOC, DEV, ERP, ATENDIMENTO), hash forte de senhas (Argon2/Bcrypt), proteção contra SQLi, XSS e CSRF.
- **Banco relacional** com integridade transacional e relacionamentos complexos (RBAC, ativos, VMs, projetos, chat, help desk).
- **Escalabilidade** e manutenção por uma equipe corporativa de TI.
- **Documentação de API** (Swagger/OpenAPI) e suporte a testes unitários e de integração.

---

## Alternativas Consideradas

| Opção | Prós | Contras |
|-------|------|--------|
| **Node.js + NestJS (TypeScript)** | Modular por design, DI nativa, TypeScript type-safety, ecossistema rico, suporte a Argon2/JWT, Clean Architecture bem documentada na comunidade. | Runtime single-thread (mitigado com workers/cluster para CPU-bound). |
| **.NET 8 (C#)** | Forte em enterprise, EF Core maduro, suporte nativo a Argon2, performance e tipagem forte. | Curva de aprendizado maior se a equipe for majoritariamente JS/TS; ecossistema mais “Microsoft-centric”. |
| **Python + FastAPI** | Rápido desenvolvimento, Pydantic para validação, async nativo. | Menos convenções para Clean Architecture; tipagem opcional; GIL para concorrência CPU-bound. |
| **Java + Spring Boot** | Muito usado em corporações, segurança e RBAC bem suportados. | Stack mais pesada e verbosa para times enxutos. |

Para **banco de dados**, a exigência é relacional e transacional:

- **PostgreSQL:** escolha recomendada — ACID, JSONB para campos flexíveis, full-text search nativo, extensões (ex: pgcrypto), ampla adoção em produção.
- **MySQL/MariaDB:** alternativa válida; menos rico em tipos e extensões que o PostgreSQL para cenários de auditoria e busca avançada.
- **SQL Server:** boa opção em ambientes já Microsoft; licenciamento e custo podem pesar.

---

## Decisão Tomada

### Backend

- **Stack:** **NestJS (Node.js) + TypeScript**
- **Justificativa:**
  - **Clean Architecture:** módulos, injeção de dependência e camadas (controllers → use cases → repositories) mapeiam bem para a estrutura definida em `02-backend-structure.md`.
  - **Segurança:** pacotes como `@nestjs/jwt`, `argon2` e `helmet` cobrem JWT, hash de senha e headers seguros; validação com `class-validator`/`class-transformer` reduz riscos de injection e dados malformados.
  - **OWASP:** middleware de autenticação, guard de setor (RBAC) e validação de entrada podem ser centralizados; documentação OpenAPI integrada via `@nestjs/swagger`.
  - **Custo e curva de aprendizado:** TypeScript é comum em frontends; reuso de tipos e menor fricção para equipes fullstack.
  - **Performance:** suficiente para uso interno corporativo; escalamento horizontal via múltiplas instâncias quando necessário.

### Banco de Dados

- **Stack:** **PostgreSQL** (versão 15 ou superior recomendada)
- **Justificativa:**
  - **Integridade:** transações, FKs e constraints alinhados ao diagrama ER (RBAC, ativos, hosts, mensagens imutáveis).
  - **Recursos:** full-text search (GIN/GiST) para o módulo de estoque; tipos `uuid`, `timestamptz`, `inet` para IP de gerência; possibilidade de pgcrypto para criptografia no DB se necessário.
  - **Custo:** open source; ampla oferta em cloud (AWS RDS, Azure Database, Supabase, etc.) e on-premise.
  - **Compatibilidade:** TypeORM e Prisma têm suporte maduro a PostgreSQL e migrations.

### Resumo da Stack para Início dos Scripts

| Componente | Tecnologia |
|------------|------------|
| Runtime | Node.js 20 LTS |
| Linguagem | TypeScript 5.x |
| Framework Backend | NestJS 10.x |
| ORM / DB Access | TypeORM 0.3.x ou Prisma 5.x (definir em ADR específico se necessário) |
| Banco de Dados | PostgreSQL 15+ |
| Autenticação | JWT (access + refresh), guard por setor (RoutePermission) |
| Senha | Argon2id (ex: `argon2`) |
| Validação de entrada | class-validator + class-transformer (ou Zod) |
| Documentação API | Swagger/OpenAPI (@nestjs/swagger) |
| Testes | Jest (unit + integration) |

---

## Consequências

- **Positivas:** Alinhamento com Clean Architecture, segurança OWASP e documentação OpenAPI desde o início; stack coerente com a estrutura de diretórios já definida.
- **Negativas:** Compromisso com ecossistema Node/TS; se a equipe for 100% .NET ou Java, pode ser necessário reavaliar em um ADR de revisão.
- **Riscos:** Manter dependências atualizadas (npm audit) e políticas de refresh token e rotação de chaves; credenciais de API em repouso com criptografia (ex: AES-256-GCM) e gestão de chaves (key_id no ER).

---

## Referências

- [NestJS Documentation](https://docs.nestjs.com)
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [PostgreSQL Full Text Search](https://www.postgresql.org/docs/current/textsearch.html)
- Diagrama ER: `docs/architecture/01-it-nexus-er-diagram.md`
- Estrutura Backend: `docs/architecture/02-backend-structure.md`
