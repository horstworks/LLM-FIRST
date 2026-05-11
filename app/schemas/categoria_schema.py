from pydantic import BaseModel, ConfigDict


class CategoriaResponse(BaseModel):
    """Resposta pública de uma categoria (somente leitura)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    natureza: str
