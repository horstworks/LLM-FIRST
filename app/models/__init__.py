# models/__init__.py
# Import all models here so SQLAlchemy knows about them
from app.models.usuario import Usuario
from app.models.categoria import Categoria
from app.models.conta import Conta
from app.models.transacao import Transacao
from app.models.grupo_transferencia import GrupoTransferencia

__all__ = [
    "Usuario",
    "Categoria",
    "Conta",
    "Transacao",
    "GrupoTransferencia",
]
