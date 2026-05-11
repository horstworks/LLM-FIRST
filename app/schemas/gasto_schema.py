from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class GastoBase(BaseModel):
    """Campos comuns para criação/atualização de gastos (despesas)."""

    conta_id: str = Field(min_length=1)
    categoria_id: int
    valor: Decimal = Field(gt=0, description="Valor sempre positivo")
    data_transacao: date
    descricao: str | None = Field(default=None, max_length=500)


class GastoCreate(GastoBase):
    """Entrada para criação de um novo gasto."""

    pass


class GastoUpdate(BaseModel):
    """Entrada para atualização parcial de um gasto existente."""

    conta_id: str | None = None
    categoria_id: int | None = None
    valor: Decimal | None = Field(default=None, gt=0)
    data_transacao: date | None = None
    descricao: str | None = Field(default=None, max_length=500)


class GastoResponse(BaseModel):
    """Resposta pública de um gasto."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    usuario_id: str
    conta_id: str
    categoria_id: int
    valor: Decimal
    data_transacao: date
    descricao: str | None = None
    criado_em: datetime