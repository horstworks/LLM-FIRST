# schemas/ — CONTEXT.md
> Contratos de entrada e saída. Independentes do banco e do HTTP.

---

## Responsabilidade

Define contratos usando Pydantic. Evolui em ritmo diferente de models/.
Um campo pode existir no banco sem ser exposto — e vice-versa.

## Arquivos

### auth_schema.py

| Schema          | Direção | Campos principais                               |
|-----------------|---------|-----------------------------------------------|
| LoginRequest    | Entrada | email: EmailStr, senha: str                   |
| RegisterRequest | Entrada | nome: str, email: EmailStr, senha: str, foto_perfil?: str |
| TokenResponse   | Saída   | access_token: str, token_type: str            |
| UserResponse    | Saída   | id, nome, email, foto_perfil?                 |

### ganho_schema.py

| Schema        | Direção | Campos principais                                                           |
|---------------|---------|----------------------------------------------------------------------------|
| GanhoCreate   | Entrada | conta_id: str, categoria_id: int, valor: Decimal (>0), data_transacao: date, descricao?: str |
| GanhoUpdate   | Entrada | mesmos campos de GanhoCreate, todos opcionais                             |
| GanhoResponse | Saída   | id, usuario_id, conta_id, categoria_id, valor, data_transacao, descricao?, criado_em |

### conta_schema.py
| Schema        | Direção | Campos principais                             |
|---------------|---------|-----------------------------------------------|
| ContaCreate   | Entrada | nome: str, tipo: str (corrente\|poupanca\|carteira\|investimento) |
| ContaResponse | Saída   | id, usuario_id, nome, tipo, moeda, criado_em  |

### categoria_schema.py
| Schema             | Direção | Campos principais      |
|--------------------|---------|------------------------|
| CategoriaResponse  | Saída   | id, nome, natureza     |

> Adicione um bloco por arquivo criado nesta pasta.

## Pode importar

- ✅ Tipos Python nativos
- ✅ pydantic — BaseModel, Field, EmailStr, ConfigDict
- ✅ uuid, datetime

## Nunca deve fazer

- ⛔ Importar de models/, services/, api/ ou core/
- ⛔ Lógica de negócio nos validators
- ⛔ Expor senha_hash em schemas Response

## Padrões

- `[Entidade]Create` — criação / `[Entidade]Update` — atualização (Optional)
- `[Entidade]Response` — saída pública sem campos sensíveis
- `ConfigDict(from_attributes=True)` em schemas de saída

## Histórico

| Data       | Arquivo       | O que mudou                         |
|------------|---------------|-------------------------------------|
| [data]     | auth_schema   | Schemas de auth criados             |
| 2026-03-05 | ganho_schema    | Schemas de ganhos (receitas) criados |
| 2026-03-05 | conta_schema    | Schemas de contas criados            |
| 2026-03-05 | categoria_schema| Schemas de categorias criados        |

