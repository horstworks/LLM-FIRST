from datetime import date, datetime

from sqlalchemy import Date, DateTime, DECIMAL, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Transacao(Base):
    """
    Tabela central de receitas e despesas.

    O tipo (receita/despesa) é determinado pela categoria.natureza.
    O valor deve ser sempre positivo; o sinal é semântico (entrada/saída).
    """

    __tablename__ = "transacoes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    usuario_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False, index=True
    )
    conta_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("contas.id", ondelete="CASCADE"), nullable=False, index=True
    )
    categoria_id: Mapped[int] = mapped_column(
        ForeignKey("categorias.id"), nullable=False, index=True
    )
    grupo_transferencia_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("grupos_transferencia.id", ondelete="SET NULL"),
        nullable=True,
    )
    valor: Mapped[float] = mapped_column(DECIMAL(15, 2), nullable=False)
    descricao: Mapped[str | None] = mapped_column(Text, nullable=True)
    data_transacao: Mapped[date] = mapped_column(Date, nullable=False)
    criado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=False), server_default=func.now()
    )

