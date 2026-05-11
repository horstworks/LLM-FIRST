# utils/ — CONTEXT.md
> Helpers puros — sem estado, sem domínio, sem HTTP.
> Se precisa saber do domínio do projeto → pertence a services/.

---

## Responsabilidade

Funções auxiliares reutilizáveis sem domínio específico.

Critério para pertencer aqui:
1. É função pura? (mesmo input → mesmo output, sem efeitos colaterais)
2. É genérica o suficiente para qualquer projeto?
3. Não contém regras de negócio deste sistema?

Se "não" a qualquer pergunta → pertence a services/.

## Arquivos

### email.py
**Funções:** `enviar_email(destinatario, assunto, corpo_html) → bool`
**Nota:** Envia — não decide quando ou por quê. Isso é services/.

### formatters.py
**Funções:** `formatar_moeda()`, `formatar_data()`, `formatar_cpf()`, `formatar_telefone()`

### validators.py
**Funções:** `validar_cpf()`, `validar_email()`, `validar_telefone()`, `validar_senha_forca()`
**Distinção:** Validar formato → utils ✅ | Validar se existe no sistema → services ✅

## Pode importar

- ✅ core/config.py — apenas para credenciais externas (SMTP)
- ✅ Libs externas
- ✅ Tipos Python nativos

## Nunca deve fazer

- ⛔ Importar de api/, services/, models/ ou schemas/
- ⛔ Lógica de negócio do domínio
- ⛔ Acessar banco
- ⛔ Estado interno entre chamadas

## Histórico

| Data   | Arquivo       | O que mudou                        |
|--------|---------------|------------------------------------|
| [data] | email         | Helper de envio de e-mail criado   |
| [data] | formatters    | Formatadores BR criados            |
| [data] | validators    | Validadores BR criados             |

