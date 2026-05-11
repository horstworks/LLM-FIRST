import uuid

from sqlalchemy.orm import Session

from app.models.conta import Conta
from app.schemas.conta_schema import ContaCreate, ContaResponse


def listar_contas(db: Session, usuario_id: str) -> list[ContaResponse]:
    """Lista contas do usuário."""
    contas = db.query(Conta).filter(Conta.usuario_id == usuario_id).all()
    return [ContaResponse.model_validate(c) for c in contas]


def criar_conta(db: Session, usuario_id: str, dados: ContaCreate) -> ContaResponse:
    """Cria uma nova conta para o usuário."""
    conta = Conta(
        id=str(uuid.uuid4()),
        usuario_id=usuario_id,
        nome=dados.nome,
        tipo=dados.tipo,
    )
    db.add(conta)
    db.commit()
    db.refresh(conta)
    return ContaResponse.model_validate(conta)


def criar_conta_padrao_se_necessario(db: Session, usuario_id: str) -> ContaResponse | None:
    """
    Cria conta 'Carteira' padrão se o usuário não tiver nenhuma.
    Retorna a conta criada ou None se já existir.
    """
    if db.query(Conta).filter(Conta.usuario_id == usuario_id).first():
        return None
    return criar_conta(
        db, usuario_id, ContaCreate(nome="Carteira", tipo="carteira")
    )
