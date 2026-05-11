from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ── Entrada ──────────────────────────────────────────────────────────────────


class LoginRequest(BaseModel):
    """Dados recebidos no endpoint de login."""
    email: EmailStr
    senha: str = Field(min_length=6, max_length=100)


class RegisterRequest(BaseModel):
    """Dados recebidos no endpoint de cadastro."""
    nome: str = Field(min_length=2, max_length=100)
    email: EmailStr
    senha: str = Field(min_length=6, max_length=100)
    foto_perfil: str | None = None


# ── Saída ────────────────────────────────────────────────────────────────────


class TokenResponse(BaseModel):
    """Resposta do endpoint de login — nunca inclui senha ou hash."""
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    """Dados públicos de um usuário — nunca inclui senha_hash."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    nome: str
    email: str
    foto_perfil: str | None = None

