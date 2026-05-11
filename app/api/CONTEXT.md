# api/ — CONTEXT.md
> Leia antes de criar ou modificar qualquer rota.
> RECEBER → VALIDAR → DELEGAR → RESPONDER. Nada além.

---

## Responsabilidade

Única camada que conhece HTTP. Transforma requisições em chamadas para
services/ e transforma os resultados em respostas HTTP.

Se está fazendo mais que 4 verbos, a lógica excedente vai para services/.

## Arquivos

### auth.py
**Rotas expostas:**
- `POST /auth/login` — autentica e retorna token JWT (uso via API/JSON)
- `POST /auth/registro` — cadastra novo usuário (form HTML, redireciona para login-form)
- `GET /auth/me` — retorna dados do usuário autenticado
- `GET /auth/registro-form` — página HTML de cadastro
- `GET /auth/login-form` — página HTML de login
- `POST /auth/login-form` — processa login HTML e redireciona para dashboard
- `GET /auth/login` — redireciona navegador para `/auth/login-form`

**Delega para:** `services/auth_service.py`
**Schemas usados:** `schemas/auth_schema.py`

### dashboard.py
**Rotas expostas:**
- `GET /dashboard/{nome_usuario}` — página principal do dashboard financeiro (HTML)

**Delega para:** (futuro) `services/dashboard_service.py` para dados de negócio
**Templates usados:** `templates/dashboard_home.html`

### ganhos.py
**Rotas expostas:**
- `POST /ganhos` — cria ganho (receita)
- `GET /ganhos` — lista ganhos do usuário
- `PUT /ganhos/{ganho_id}` — atualiza ganho
- `DELETE /ganhos/{ganho_id}` — remove ganho

**Delega para:** `services/ganho_service.py`
**Schemas usados:** `schemas/ganho_schema.py`

### contas.py
**Rotas expostas:**
- `GET /contas` — lista contas do usuário (cria conta padrão se vazio)
- `POST /contas` — cria conta

**Delega para:** `services/conta_service.py`
**Schemas usados:** `schemas/conta_schema.py`

### categorias.py
**Rotas expostas:**
- `GET /categorias` — lista categorias (filtro opcional natureza=receita|despesa)

**Delega para:** `services/categoria_service.py`
**Schemas usados:** `schemas/categoria_schema.py`

> Adicione um bloco por arquivo criado nesta pasta.

## Pode importar

- ✅ services/ — delegar lógica
- ✅ schemas/ — validar entrada e tipar saída
- ✅ core/security.py — DI de autenticação
- ✅ core/database.py — get_db como dependência

## Nunca deve fazer

- ⛔ Lógica de negócio — nenhuma regra ou cálculo de domínio
- ⛔ Acessar models/ diretamente — nunca queries ORM aqui
- ⛔ Manipular objetos ORM — apenas schemas entram e saem
- ⛔ Importar de outros arquivos de api/
- ⛔ if/else com regras de domínio

## Padrões

- `router = APIRouter(prefix="/prefixo", tags=["Tag"])`
- Router registrado em main.py — nunca em outro lugar
- Toda rota usa `response_model`
- Erros de negócio → capturar e converter em HTTPException

## Histórico

| Data       | Arquivo      | O que mudou                                                                 |
|------------|--------------|-----------------------------------------------------------------------------|
| [data]     | Todos        | Camada criada                                                               |
| 2026-03-05 | auth.py      | Removido import de `app.main` para evitar ciclo                            |
| 2026-03-05 | auth.py      | `POST /auth/registro` passou a aceitar dados de formulário HTML            |
| 2026-03-05 | auth.py      | Adicionados rotas HTML de login (`login-form`) e redirect para dashboard   |
| 2026-03-05 | dashboard.py | Rota HTML principal de dashboard criada                                    |
| 2026-03-05 | ganhos.py    | API REST CRUD de ganhos criada                                             |
| 2026-03-05 | contas.py    | API REST de contas criada                                                  |
| 2026-03-05 | categorias.py| API REST de categorias criada                                              |
| 2026-03-05 | auth.py      | Token via cookie no login-form; get_current_user aceita cookie; logout     |

