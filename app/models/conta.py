from datetime import datetime

from sqlalchemy import DateTime, Enum, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Conta(Base):
    """
    Conta financeira pertencente a um usuário.

    Saldo NÃO é armazenado — deve ser calculado a partir das transações.
    """

    __tablename__ = "contas"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    usuario_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    nome: Mapped[str] = mapped_column(String(100), nullable=False)
    tipo: Mapped[str] = mapped_column(
        Enum("corrente", "poupanca", "carteira", "investimento", name="tipo_conta"),
        nullable=False,
    )
    moeda: Mapped[str] = mapped_column(String(10), nullable=False, default="BRL")
    criado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=False), server_default=func.now()
    )

