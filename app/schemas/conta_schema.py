from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ContaCreate(BaseModel):
    """Entrada para criação de uma nova conta."""

    nome: str = Field(min_length=1, max_length=100)
    tipo: str = Field(pattern="^(corrente|poupanca|carteira|investimento)$")


class ContaResponse(BaseModel):
    """Resposta pública de uma conta."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    usuario_id: str
    nome: str
    tipo: str
    moeda: str = "BRL"
    criado_em: datetime
