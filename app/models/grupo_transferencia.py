from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class GrupoTransferencia(Base):
    """
    Agrupa transações complementares de transferência entre contas.

    Quando um usuário transfere de Conta A para Conta B:
    - Uma transação de despesa é registrada em A
    - Uma transação de receita é registrada em B
    - Ambas compartilham o mesmo grupo_transferencia_id

    Isso garante rastreabilidade e evita duplicação de valor.
    """

    __tablename__ = "grupos_transferencia"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    usuario_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False, index=True
    )
    criado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=False), server_default=func.now()
    )
