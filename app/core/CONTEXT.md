# core/ — CONTEXT.md
> Leia antes de modificar qualquer arquivo em core/.
> Modificar core/ é decisão de arquitetura — não de feature.

---

## Responsabilidade

Fundação da aplicação. Fornece recursos primitivos para todas as camadas.
Não conhece nenhuma outra camada do projeto — apenas libs externas.

Critério antes de modificar: "É infraestrutura primitiva ou lógica de negócio?"
Se for lógica de negócio → não pertence aqui.

## Arquivos

### config.py
**O que faz:** Carrega e valida todas as variáveis de ambiente.
**Como faz:** pydantic-settings com BaseSettings. Lê do arquivo .env.
**Exporta:** `settings` — singleton, única instância de configuração do projeto.
**Regra:** Nunca instanciar `Settings()` fora deste arquivo.
Inclui configuração de conexão MySQL via `DATABASE_URL` e parâmetros de pool
(`DB_POOL_SIZE`, `DB_MAX_OVERFLOW`, `DB_POOL_RECYCLE`).

### security.py
**O que faz:** JWT (criar/verificar token) e senha (hash/verificar via bcrypt).
**Exporta:** `criar_token()`, `verificar_token()`, `hash_senha()`, `verificar_senha()`
**CRÍTICO:** NÃO acessa banco. NÃO contém lógica de negócio.
Buscar usuário para validar = responsabilidade de services/.
Usa biblioteca `bcrypt` diretamente (evita incompatibilidade passlib/bcrypt 4.1+).

### database.py
**O que faz:** Configura conexão com o banco (MySQL, via SQLAlchemy 2.0).
**Exporta:** `engine`, `Base`, `get_db()` (generator para DI do FastAPI)
**CRÍTICO:** Configura conexão — não executa queries.
Usa pool de conexões com `pool_pre_ping` e parâmetros vindos de `settings`
para evitar conexões quebradas (comportamento comum em MySQL).
Sempre use `get_db()` como dependency injection — nunca `SessionLocal()` diretamente.

## Pode importar

- ✅ Bibliotecas externas (requirements.txt) — e nada mais.

## Nunca deve fazer

- ⛔ Importar de api/, services/, models/, schemas/ ou utils/
- ⛔ Executar queries no banco
- ⛔ Conter regras de negócio
- ⛔ Instanciar Settings() fora de config.py
- ⛔ Usar os.environ diretamente — sempre via settings

## Padrões

- Algoritmo JWT: HS256
- Hash de senha: bcrypt
- `get_db()` é generator — use sempre como DI do FastAPI
- Banco padrão: MySQL (`mysql+mysqlconnector` via `DATABASE_URL`)

## Histórico

| Data   | Arquivo   | O que mudou            |
|--------|-----------|------------------------|
| [data] | Todos     | Camada criada          |

