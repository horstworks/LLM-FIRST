# models/ — CONTEXT.md
> Espelho fiel do banco. Toda mudança aqui exige Alembic migration.

---

## Responsabilidade

Entidades ORM — representação Python das tabelas do banco.
Sem lógica de negócio. Sem validações. Sem HTTP.

## Arquivos

### usuario.py
**Tabela:** `usuarios`
**Campos:** id (CHAR(36) UUID), nome, email, senha_hash, foto_perfil, criado_em, atualizado_em
**Relacionamentos:** ainda nenhum mapeado aqui (mas referenciado por contas, transações, etc. no banco)

### categoria.py
**Tabela:** `categorias`
**Campos:** id (INT PK), nome, natureza ('receita' | 'despesa'), ativo
**Observações:** categorias são globais, não pertencem a um usuário específico.

### conta.py
**Tabela:** `contas`
**Campos:** id (CHAR(36) UUID), usuario_id, nome, tipo, moeda, criado_em
**Observações:** saldo NÃO é armazenado — é derivado das transações.

### transacao.py
**Tabela:** `transacoes`
**Campos:** id (CHAR(36) UUID), usuario_id, conta_id, categoria_id, grupo_transferencia_id?,
valor (DECIMAL > 0), descricao, data_transacao, criado_em
**Observações:** natureza (receita/despesa) vem de categorias.natureza.

### grupo_transferencia.py
**Tabela:** `grupos_transferencia`
**Campos:** id (CHAR(36) UUID), usuario_id, criado_em
**Observações:** agrupa transações complementares de transferência entre contas do mesmo usuário.

## Pode importar

- ✅ core/database.py — Base e tipos de sessão
- ✅ Tipos ORM — Column, String, Boolean, DateTime, ForeignKey
- ✅ Tipos Python — uuid, datetime

## Nunca deve fazer

- ⛔ Importar de api/, services/, schemas/ ou utils/
- ⛔ Conter lógica de negócio
- ⛔ Fazer queries
- ⛔ Alterar banco sem migration

## Padrões

- Classe: singular PascalCase — Usuario, Conta, Transacao
- Tabela: plural snake_case — usuarios, contas, transacoes
- Todo model herda de Base (core/database.py)
- Timestamps seguem convenção do banco (`criado_em`, `atualizado_em`)
- Migrations via Alembic — nunca create_all() em produção

## Mapa de relacionamentos

- `transacoes.usuario_id` → `usuarios.id` (CASCADE)
- `transacoes.conta_id` → `contas.id` (CASCADE)
- `transacoes.categoria_id` → `categorias.id`
- `transacoes.grupo_transferencia_id` → `grupos_transferencia.id` (SET NULL, nullable)
- `grupos_transferencia.usuario_id` → `usuarios.id` (CASCADE)

## Histórico

| Data       | Tabela              | O que mudou                                   |
|------------|---------------------|-----------------------------------------------|
| [data]     | usuarios            | Tabela de usuários integrada ao ORM           |
| 2026-03-05 | categorias          | Tabela de categorias integrada ao ORM         |
| 2026-03-05 | contas              | Tabela de contas integrada ao ORM             |
| 2026-03-05 | transacoes          | Tabela de transações integrada ao ORM         |
| 2026-04-27 | grupos_transferencia| Tabela de grupos de transferência criada      |

