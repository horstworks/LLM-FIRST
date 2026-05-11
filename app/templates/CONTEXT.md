# templates/ — CONTEXT.md
> Apresentação pura. Zero lógica de negócio aqui.

---

## Responsabilidade

HTML renderizado pelo servidor via Jinja2. O template apenas exibe.
Toda lógica vem pré-processada de services/, entregue via api/.

## Arquivos

### base.html
**Blocos disponíveis:**
- `{% block title %}` — título da página
- `{% block content %}` — conteúdo principal
- `{% block scripts %}` — scripts específicos
- `{% block styles %}` — estilos específicos

### auth_registro.html
Extende: `base.html`
Renderizado por: rota de registro em `api/auth.py`
Conteúdo: formulário simples de cadastro de usuário (nome, email, senha, foto_perfil opcional)

### auth_login.html
Extende: `base.html`
Renderizado por: rota de login-form em `api/auth.py`
Conteúdo: formulário simples de login (email, senha)

### dashboard_home.html
Extende: `base.html`
Renderizado por: rota de dashboard em `api/dashboard.py`
Conteúdo: página principal do dashboard financeiro com navegação para ganhos, gastos,
transferências, investimentos, relatórios e configurações (sem lógica de negócio).
Modal "Novo ganho" para CRUD de receitas. Consome APIs via `static/js/main.js`.

> Adicione um bloco por template criado nesta pasta.

## Pode usar

- ✅ Variáveis de contexto passadas pela rota (api/)
- ✅ Filtros nativos Jinja2
- ✅ Herança de templates

## Nunca deve fazer

- ⛔ Lógica de negócio
- ⛔ Queries ou acesso ao banco
- ⛔ Condicionais complexas — processe em services/ antes

## Padrões

- Todo template: `{% extends "base.html" %}`
- Nomes: snake_case — lista_produtos.html, detalhe_pedido.html

## Histórico

| Data       | Arquivo            | O que mudou                               |
|------------|--------------------|-------------------------------------------|
| [data]     | base.html          | Layout base criado                        |
| [data]     | auth_registro.html | Página genérica de cadastro de usuário    |
| 2026-03-05 | auth_login.html    | Página simples de login criada            |
| 2026-03-05 | dashboard_home.html| Página principal de dashboard criada      |
| 2026-03-05 | dashboard_home.html| Modal Novo ganho + integração com APIs    |

