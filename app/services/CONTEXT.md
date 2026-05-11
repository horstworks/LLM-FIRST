# services/ — CONTEXT.md
> O coração do sistema. Toda a inteligência vive aqui.
> Um service não sabe que HTTP existe.

---

## Responsabilidade

Contém TODA a lógica de negócio — e apenas isso. Recebe dados tipados,
aplica regras, retorna dados tipados.

Teste de coerência: se um teste de service precisar de um cliente HTTP,
a lógica está no lugar errado.

## Arquivos

### auth_service.py
**Funções:**
- `autenticar_usuario(db, email, senha)` → `str | None` (token ou None)
- `registrar_usuario(db, dados: RegisterRequest)` → `UserResponse`
- `buscar_usuario_por_id(db, id)` → `Usuario | None`

**Regras de negócio:**
- E-mail deve ser único — lança ValueError se duplicado
- Senha armazenada sempre como hash bcrypt
- Token com expiração definida em core/config.py
- Todo dado financeiro é sempre vinculado a um usuário autenticado

### ganho_service.py
**Funções:**
- `criar_ganho(db, usuario_id, dados: GanhoCreate)` → `GanhoResponse`
- `listar_ganhos(db, usuario_id, data_inicio?, data_fim?)` → `list[GanhoResponse]`
- `atualizar_ganho(db, usuario_id, ganho_id, dados: GanhoUpdate)` → `GanhoResponse`
- `remover_ganho(db, usuario_id, ganho_id)` → `None`

**Regras de negócio:**
- valor de ganho sempre > 0
- conta deve pertencer ao usuário
- categoria deve existir e ter natureza 'receita'

### conta_service.py
**Funções:**
- `listar_contas(db, usuario_id)` → `list[ContaResponse]`
- `criar_conta(db, usuario_id, dados: ContaCreate)` → `ContaResponse`
- `criar_conta_padrao_se_necessario(db, usuario_id)` → `ContaResponse | None`

### categoria_service.py
**Funções:**
- `listar_categorias_por_natureza(db, natureza?)` → `list[CategoriaResponse]`

> Adicione um bloco por arquivo criado nesta pasta.

## Pode importar

- ✅ models/ — operações ORM
- ✅ schemas/ — tipagem de parâmetros e retornos
- ✅ core/security.py — token e senha
- ✅ core/config.py — configurações
- ✅ utils/ — helpers auxiliares

## Nunca deve fazer

- ⛔ Importar Request, Response, HTTPException
- ⛔ Retornar status codes HTTP
- ⛔ Fazer commit/rollback — responsabilidade de quem chama
- ⛔ Acessar api/

## Padrões

- `def fn(db: Session, dados: Schema) → Schema`
- Nomenclatura: `verbo_entidade` — buscar_usuario, criar_pedido
- Exceções de domínio: Python nativas — nunca HTTPException
- Retorno: ORM ou schema — nunca dicionário solto

## Histórico

| Data       | Arquivo          | O que mudou                         |
|------------|------------------|-------------------------------------|
| [data]     | Todos            | Camada criada                       |
| 2026-03-05 | ganho_service     | Regras de negócio de ganhos criadas  |
| 2026-03-05 | conta_service     | CRUD de contas criado                |
| 2026-03-05 | categoria_service | Listagem de categorias criada        |

