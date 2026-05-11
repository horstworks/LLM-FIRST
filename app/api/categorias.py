from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.auth import get_current_user
from app.core.database import get_db
from app.schemas.auth_schema import UserResponse
from app.schemas.categoria_schema import CategoriaResponse
from app.services import categoria_service

router = APIRouter(prefix="/categorias", tags=["Categorias"])


@router.get("", response_model=list[CategoriaResponse])
def listar_categorias(
    natureza: str | None = None,
    db: Session = Depends(get_db),
    usuario: UserResponse = Depends(get_current_user),
):
    """Lista categorias, opcionalmente filtradas por natureza (receita/despesa)."""
    return categoria_service.listar_categorias_por_natureza(db, natureza)
