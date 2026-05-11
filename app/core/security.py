from datetime import datetime, timedelta, timezone
from typing import Any

import bcrypt
from jose import JWTError, jwt

from app.core.config import settings

# Bcrypt aceita no máximo 72 bytes — truncar para evitar ValueError
_BCRYPT_MAX_BYTES = 72


def _senha_bytes(senha: str) -> bytes:
    """Converte senha para bytes, truncando ao limite do bcrypt."""
    b = senha.encode("utf-8")
    return b[:_BCRYPT_MAX_BYTES] if len(b) > _BCRYPT_MAX_BYTES else b


# ── Senha ────────────────────────────────────────────────────────────────────


def hash_senha(senha: str) -> str:
    """Retorna o hash bcrypt de uma senha em texto plano."""
    return bcrypt.hashpw(_senha_bytes(senha), bcrypt.gensalt(rounds=12)).decode("utf-8")


def verificar_senha(senha_plana: str, senha_hash: str) -> bool:
    """Compara senha em texto plano com hash armazenado."""
    return bcrypt.checkpw(_senha_bytes(senha_plana), senha_hash.encode("utf-8"))


# ── Token JWT ────────────────────────────────────────────────────────────────


def criar_token(dados: dict[str, Any], expira_em: timedelta | None = None) -> str:
    """
    Gera um token JWT assinado.

    Uso típico neste projeto financeiro:
    - sub: id do usuário (UUID)
    - email: e-mail do usuário autenticado
    - scope (opcional): pode indicar escopos como "financial:read"

    ATENÇÃO: Esta função é pura — não acessa banco de dados.
    A decisão de QUANDO criar o token pertence a services/.
    """
    payload: dict[str, Any] = dados.copy()
    agora = datetime.now(timezone.utc)
    expiracao = agora + (expira_em or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    payload.update(
        {
            "exp": expiracao,
            "iat": agora,
            "iss": "gerenciador_financeiro",  # emissor lógico do token
        }
    )
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def verificar_token(token: str) -> dict[str, Any] | None:
    """
    Decodifica e valida um token JWT.
    Retorna o payload se válido, None se inválido ou expirado.

    ATENÇÃO: Esta função é pura — não acessa banco de dados.
    A validação de usuário pertence a services/.
    """
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return None

