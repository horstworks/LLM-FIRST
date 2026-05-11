from datetime import date
import uuid

from sqlalchemy.orm import Session

from app.models.conta import Conta
from app.models.categoria import Categoria
from app.models.transacao import Transacao
from app.schemas.gasto_schema import GastoCreate, GastoResponse, GastoUpdate


def _gerar_uuid() -> str:
    """Gera um UUID único para novas transações."""
    return str(uuid.uuid4())


def _assert_mesma_conta_do_usuario(db: Session, usuario_id: str, conta_id: str) -> None:
    conta = db.query(Conta).filter(Conta.id == conta_id).first()
    if not conta or conta.usuario_id != usuario_id:
        raise ValueError("Conta inválida para este usuário.")


def _assert_categoria_despesa(db: Session, categoria_id: int) -> None:
    categoria = db.query(Categoria).filter(Categoria.id == categoria_id).first()
    if not categoria:
        raise ValueError("Categoria inexistente.")
    if categoria.natureza != "despesa":
        raise ValueError("Categoria selecionada não é de despesa.")


def criar_gasto(db: Session, usuario_id: str, dados: GastoCreate) -> GastoResponse:
    """
    Cria um novo gasto (despesa) para o usuário.

    Regras:
    - valor sempre positivo
    - categoria deve ter natureza 'despesa'
    - conta deve pertencer ao usuário
    """
    _assert_mesma_conta_do_usuario(db, usuario_id, dados.conta_id)
    _assert_categoria_despesa(db, dados.categoria_id)

    transacao = Transacao(
        id=_gerar_uuid(),
        usuario_id=usuario_id,
        conta_id=dados.conta_id,
        categoria_id=dados.categoria_id,
        valor=float(dados.valor),
        descricao=dados.descricao,
        data_transacao=dados.data_transacao,
    )
    db.add(transacao)
    db.commit()
    db.refresh(transacao)
    return GastoResponse.model_validate(transacao)


def listar_gastos(
    db: Session,
    usuario_id: str,
    data_inicio: date | None = None,
    data_fim: date | None = None,
) -> list[GastoResponse]:
    """
    Lista gastos (despesas) do usuário, com filtro opcional por período.
    """
    query = (
        db.query(Transacao)
        .join(Categoria, Transacao.categoria_id == Categoria.id)
        .filter(
            Transacao.usuario_id == usuario_id,
            Categoria.natureza == "despesa",
        )
    )

    if data_inicio:
        query = query.filter(Transacao.data_transacao >= data_inicio)
    if data_fim:
        query = query.filter(Transacao.data_transacao <= data_fim)

    transacoes = query.order_by(Transacao.data_transacao.desc()).all()
    return [GastoResponse.model_validate(t) for t in transacoes]


def obter_gasto(db: Session, usuario_id: str, gasto_id: str) -> GastoResponse | None:
    """
    Obtém um gasto específico do usuário.
    """
    transacao = (
        db.query(Transacao)
        .join(Categoria, Transacao.categoria_id == Categoria.id)
        .filter(
            Transacao.id == gasto_id,
            Transacao.usuario_id == usuario_id,
            Categoria.natureza == "despesa",
        )
        .first()
    )
    return GastoResponse.model_validate(transacao) if transacao else None


def atualizar_gasto(
    db: Session, usuario_id: str, gasto_id: str, dados: GastoUpdate
) -> GastoResponse | None:
    """
    Atualiza um gasto existente do usuário.
    """
    transacao = (
        db.query(Transacao)
        .join(Categoria, Transacao.categoria_id == Categoria.id)
        .filter(
            Transacao.id == gasto_id,
            Transacao.usuario_id == usuario_id,
            Categoria.natureza == "despesa",
        )
        .first()
    )

    if not transacao:
        return None

    # Validar conta se fornecida
    if dados.conta_id is not None:
        _assert_mesma_conta_do_usuario(db, usuario_id, dados.conta_id)
        transacao.conta_id = dados.conta_id

    # Validar categoria se fornecida
    if dados.categoria_id is not None:
        _assert_categoria_despesa(db, dados.categoria_id)
        transacao.categoria_id = dados.categoria_id

    # Atualizar outros campos
    if dados.valor is not None:
        transacao.valor = float(dados.valor)
    if dados.data_transacao is not None:
        transacao.data_transacao = dados.data_transacao
    if dados.descricao is not None:
        transacao.descricao = dados.descricao

    db.commit()
    db.refresh(transacao)
    return GastoResponse.model_validate(transacao)


def excluir_gasto(db: Session, usuario_id: str, gasto_id: str) -> bool:
    """
    Exclui um gasto do usuário.
    """
    transacao = (
        db.query(Transacao)
        .join(Categoria, Transacao.categoria_id == Categoria.id)
        .filter(
            Transacao.id == gasto_id,
            Transacao.usuario_id == usuario_id,
            Categoria.natureza == "despesa",
        )
        .first()
    )

    if not transacao:
        return False

    db.delete(transacao)
    db.commit()
    return True