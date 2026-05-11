# [NOME DO PROJETO] — CONTEXT.md
> Arquivo raiz. Leia este arquivo PRIMEIRO, antes de qualquer outro.
> Ele define as regras globais que se aplicam a todas as camadas.

---

## Identidade do Projeto

| Campo          | Valor                                      |
|----------------|--------------------------------------------|
| Nome           | [PREENCHA: nome do projeto]                |
| Tipo           | [PREENCHA: API REST / Web App / Híbrido]   |
| Linguagem      | Python 3.11+                               |
| Framework      | FastAPI                                    |
| Banco          | MySQL                                      |
| ORM            | SQLAlchemy 2.0 (mysql+mysqlconnector)      |
| Autenticação   | JWT (python-jose + bcrypt)                 |
| Templates      | Jinja2                                     |
| Migrations     | Alembic                                    |
| Status         | Em desenvolvimento                         |

## O que este projeto faz

Esta aplicação permite que cada usuário controle integralmente sua vida financeira
de forma organizada e estruturada. O sistema registra receitas, despesas,
transferências entre contas e investimentos, sempre vinculando cada dado ao
respectivo usuário autenticado.

As categorias financeiras são padronizadas e compartilhadas entre todos os
usuários, garantindo consistência na classificação das transações. Saldos e
posições de investimento não são armazenados diretamente — são derivados das
movimentações registradas, garantindo integridade e rastreabilidade ao longo
do tempo.

## Estrutura de Camadas

| Pasta       | Responsabilidade única                            | Pode importar de            |
|-------------|---------------------------------------------------|-----------------------------|
| core/       | Config, segurança primitiva e conexão com banco   | Apenas libs externas        |
| api/        | Receber, validar com schemas, delegar, responder  | services/, schemas/, core/  |
| services/   | Toda a lógica de negócio — sem conhecer HTTP      | models/, schemas/, core/, utils/ |
| models/     | Entidades ORM — espelho fiel do banco             | core/database.py            |
| schemas/    | Contratos Pydantic de entrada e saída             | Apenas tipos Python nativos |
| templates/  | HTML renderizado — zero lógica de negócio         | Nenhum módulo Python        |
| utils/      | Funções auxiliares puras, sem estado              | core/config.py              |

## Fluxo de Dependência Global

```
HTTP Request
     ↓
  api/          ← única camada que conhece HTTP
     ↓
services/       ← única camada com lógica de negócio
     ↓
models/ + schemas/
     ↓
core/           ← não conhece nenhuma camada acima
```

**Regra absoluta:** Nenhuma camada importa de uma camada acima no fluxo.

## Variáveis de Ambiente

| Variável                    | Descrição                   |
|-----------------------------|-----------------------------|
| DATABASE_URL                | String de conexão           |
| SECRET_KEY                  | Chave para JWT              |
| ACCESS_TOKEN_EXPIRE_MINUTES | Expiração do token          |
| REFRESH_TOKEN_EXPIRE_DAYS   | Expiração do refresh token  |

> Nunca hardcode. Sempre acesse via `core/config.py` → `settings`.

## Restrições Globais — NUNCA viole

- ⛔ Nunca lógica de negócio em api/
- ⛔ Nunca acessar banco diretamente em api/ — sempre via services/
- ⛔ Nunca importar de api/ ou services/ dentro de core/
- ⛔ Nunca hardcodar segredos no código
- ⛔ Nunca colocar lógica de domínio em utils/
- ⛔ Nunca modificar core/ para implementar uma feature

## Decisões de Arquitetura

| Data       | Decisão                     | Motivo                              |
|------------|-----------------------------|-------------------------------------|
| [data]     | Estrutura inicial criada    | LLM-First Architecture v0.1         |
| [data]     | Banco definido como MySQL   | Integração com schema financeiro    |

## Histórico

| Data       | O que mudou                 | Camada                              |
|------------|-----------------------------|-------------------------------------|
| [data]     | Projeto inicializado        | Todas                               |
| 2026-03-05 | Pacote `app` criado         | app/ (imports absolutos `app.*`)   |
| 2026-03-05 | Frontend modal Novo ganho   | static/js, dashboard, APIs contas/categorias/ganhos |

> Próximo arquivo a ler: app/core/CONTEXT.md

