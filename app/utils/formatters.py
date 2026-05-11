from datetime import datetime


def formatar_moeda(valor: float, simbolo: str = "R$") -> str:
    """Formata um valor float como moeda brasileira. Ex: 1234.5 → 'R$ 1.234,50'"""
    return f"{simbolo} {valor:_.2f}".replace("_", ".").replace(".", ",", 1)


def formatar_data(dt: datetime, formato: str = "%d/%m/%Y") -> str:
    """Formata um objeto datetime para string. Padrão: DD/MM/AAAA"""
    return dt.strftime(formato)


def formatar_cpf(cpf: str) -> str:
    """Formata uma string de 11 dígitos como CPF. Ex: '12345678901' → '123.456.789-01'"""
    digitos = "".join(c for c in cpf if c.isdigit())
    if len(digitos) != 11:
        return cpf
    return f"{digitos[:3]}.{digitos[3:6]}.{digitos[6:9]}-{digitos[9:]}"


def formatar_telefone(tel: str) -> str:
    """Formata telefone BR. Ex: '11999998888' → '(11) 99999-8888'"""
    digitos = "".join(c for c in tel if c.isdigit())
    if len(digitos) == 11:
        return f"({digitos[:2]}) {digitos[2:7]}-{digitos[7:]}"
    if len(digitos) == 10:
        return f"({digitos[:2]}) {digitos[2:6]}-{digitos[6:]}"
    return tel

