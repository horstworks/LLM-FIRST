from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.auth import get_current_user
from app.core.database import get_db
from app.schemas.auth_schema import UserResponse
from app.schemas.gasto_schema import GastoCreate, GastoResponse, GastoUpdate
from app.services import gasto_service

router = APIRouter(prefix="/gastos", tags=["Gastos"])


@router.post("", response_model=GastoResponse, status_code=status.HTTP_201_CREATED)
def criar_gasto_endpoint(
    dados: GastoCreate,
    db: Session = Depends(get_db),
    usuario: UserResponse = Depends(get_current_user),
):
    """
    Cria um novo gasto (despesa) para o usuário autenticado.
    """
    try:
        return gasto_service.criar_gasto(db, usuario_id=usuario.id, dados=dados)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("", response_model=list[GastoResponse])
def listar_gastos_endpoint(
    data_inicio: date | None = None,
    data_fim: date | None = None,
    db: Session = Depends(get_db),
    usuario: UserResponse = Depends(get_current_user),
):
    """
    Lista gastos (despesas) do usuário autenticado, com filtro opcional por período.
    """
    return gasto_service.listar_gastos(
        db,
        usuario_id=usuario.id,
        data_inicio=data_inicio,
        data_fim=data_fim,
    )


@router.put("/{gasto_id}", response_model=GastoResponse)
def atualizar_gasto_endpoint(
    gasto_id: str,
    dados: GastoUpdate,
    db: Session = Depends(get_db),
    usuario: UserResponse = Depends(get_current_user),
):
    """
    Atualiza um gasto existente do usuário autenticado.
    """
    gasto = gasto_service.atualizar_gasto(db, usuario_id=usuario.id, gasto_id=gasto_id, dados=dados)
    if not gasto:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Gasto não encontrado.")
    return gasto


@router.delete("/{gasto_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_gasto_endpoint(
    gasto_id: str,
    db: Session = Depends(get_db),
    usuario: UserResponse = Depends(get_current_user),
):
    """
    Exclui um gasto do usuário autenticado.
    """
    if not gasto_service.excluir_gasto(db, usuario_id=usuario.id, gasto_id=gasto_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Gasto não encontrado.")