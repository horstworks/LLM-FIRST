from sqlalchemy.orm import Session

from app.models.categoria import Categoria
from app.schemas.categoria_schema import CategoriaResponse


def listar_categorias_por_natureza(
    db: Session, natureza: str | None = None
) -> list[CategoriaResponse]:
    """Lista categorias ativas, opcionalmente filtradas por natureza (receita/despesa)."""
    query = db.query(Categoria).filter(Categoria.ativo == True)
    if natureza:
        query = query.filter(Categoria.natureza == natureza)
    categorias = query.order_by(Categoria.nome).all()
    return [CategoriaResponse.model_validate(c) for c in categorias]
