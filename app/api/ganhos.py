from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.auth import get_current_user
from app.core.database import get_db
from app.schemas.auth_schema import UserResponse
from app.schemas.ganho_schema import GanhoCreate, GanhoResponse, GanhoUpdate
from app.services import ganho_service

router = APIRouter(prefix="/ganhos", tags=["Ganhos"])


@router.post("", response_model=GanhoResponse, status_code=status.HTTP_201_CREATED)
def criar_ganho_endpoint(
    dados: GanhoCreate,
    db: Session = Depends(get_db),
    usuario: UserResponse = Depends(get_current_user),
):
    """
    Cria um novo ganho (receita) para o usuário autenticado.
    """
    try:
        return ganho_service.criar_ganho(db, usuario_id=usuario.id, dados=dados)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("", response_model=list[GanhoResponse])
def listar_ganhos_endpoint(
    data_inicio: date | None = None,
    data_fim: date | None = None,
    db: Session = Depends(get_db),
    usuario: UserResponse = Depends(get_current_user),
):
    """
    Lista ganhos (receitas) do usuário autenticado, com filtro opcional por período.
    """
    return ganho_service.listar_ganhos(
        db,
        usuario_id=usuario.id,
        data_inicio=data_inicio,
        data_fim=data_fim,
    )


@router.put("/{ganho_id}", response_model=GanhoResponse)
def atualizar_ganho_endpoint(
    ganho_id: str,
    dados: GanhoUpdate,
    db: Session = Depends(get_db),
    usuario: UserResponse = Depends(get_current_user),
):
    """
    Atualiza parcialmente um ganho do usuário autenticado.
    """
    try:
        return ganho_service.atualizar_ganho(
            db,
            usuario_id=usuario.id,
            ganho_id=ganho_id,
            dados=dados,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.delete("/{ganho_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover_ganho_endpoint(
    ganho_id: str,
    db: Session = Depends(get_db),
    usuario: UserResponse = Depends(get_current_user),
):
    """
    Remove um ganho do usuário autenticado.
    """
    try:
        ganho_service.remover_ganho(db, usuario_id=usuario.id, ganho_id=ganho_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

