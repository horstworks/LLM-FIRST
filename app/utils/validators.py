import re


def validar_cpf(cpf: str) -> bool:
    """
    Valida formato e dígitos verificadores de um CPF.
    Aceita CPF com ou sem formatação.

    ATENÇÃO: Valida formato — não verifica se está cadastrado no sistema.
    Verificação de existência pertence a services/.
    """
    digitos = "".join(c for c in cpf if c.isdigit())
    if len(digitos) != 11 or len(set(digitos)) == 1:
        return False

    def calcular_digito(sequencia: str, peso_inicial: int) -> int:
        total = sum(int(d) * p for d, p in zip(sequencia, range(peso_inicial, 1, -1)))
        resto = (total * 10) % 11
        return 0 if resto == 10 else resto

    if int(digitos[9]) != calcular_digito(digitos[:9], 10):
        return False
    if int(digitos[10]) != calcular_digito(digitos[:10], 11):
        return False
    return True


def validar_email(email: str) -> bool:
    """Valida formato básico de e-mail via regex."""
    padrao = r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(padrao, email.strip()))


def validar_telefone(tel: str) -> bool:
    """Valida telefone brasileiro (10 ou 11 dígitos)."""
    digitos = "".join(c for c in tel if c.isdigit())
    return len(digitos) in (10, 11)


def validar_senha_forca(senha: str) -> tuple[bool, str]:
    """
    Valida força de senha.
    Retorna (True, "") se válida, (False, motivo) se não.
    """
    if len(senha) < 8:
        return False, "Senha deve ter ao menos 8 caracteres."
    if not re.search(r"[A-Z]", senha):
        return False, "Senha deve ter ao menos uma letra maiúscula."
    if not re.search(r"[0-9]", senha):
        return False, "Senha deve ter ao menos um número."
    return True, ""

