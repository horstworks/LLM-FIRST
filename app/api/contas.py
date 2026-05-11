from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.auth import get_current_user
from app.core.database import get_db
from app.schemas.auth_schema import UserResponse
from app.schemas.conta_schema import ContaCreate, ContaResponse
from app.services import conta_service

router = APIRouter(prefix="/contas", tags=["Contas"])


@router.get("", response_model=list[ContaResponse])
def listar_contas(
    db: Session = Depends(get_db),
    usuario: UserResponse = Depends(get_current_user),
):
    """Lista contas do usuário. Cria conta 'Carteira' padrão se não houver nenhuma."""
    contas = conta_service.listar_contas(db, usuario.id)
    if not contas:
        conta_service.criar_conta_padrao_se_necessario(db, usuario.id)
        contas = conta_service.listar_contas(db, usuario.id)
    return contas


@router.post("", response_model=ContaResponse, status_code=status.HTTP_201_CREATED)
def criar_conta(
    dados: ContaCreate,
    db: Session = Depends(get_db),
    usuario: UserResponse = Depends(get_current_user),
):
    """Cria uma nova conta para o usuário autenticado."""
    return conta_service.criar_conta(db, usuario.id, dados)
