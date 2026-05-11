from datetime import date

from sqlalchemy.orm import Session

from app.models.conta import Conta
from app.models.categoria import Categoria
from app.models.transacao import Transacao
from app.schemas.ganho_schema import GanhoCreate, GanhoResponse, GanhoUpdate


def _assert_mesma_conta_do_usuario(db: Session, usuario_id: str, conta_id: str) -> None:
    conta = db.query(Conta).filter(Conta.id == conta_id).first()
    if not conta or conta.usuario_id != usuario_id:
        raise ValueError("Conta inválida para este usuário.")


def _assert_categoria_receita(db: Session, categoria_id: int) -> None:
    categoria = db.query(Categoria).filter(Categoria.id == categoria_id).first()
    if not categoria:
        raise ValueError("Categoria inexistente.")
    if categoria.natureza != "receita":
        raise ValueError("Categoria selecionada não é de receita.")


def criar_ganho(db: Session, usuario_id: str, dados: GanhoCreate) -> GanhoResponse:
    """
    Cria um novo ganho (receita) para o usuário.

    Regras:
    - valor sempre positivo
    - categoria deve ter natureza 'receita'
    - conta deve pertencer ao usuário
    """
    _assert_mesma_conta_do_usuario(db, usuario_id, dados.conta_id)
    _assert_categoria_receita(db, dados.categoria_id)

    transacao = Transacao(
        id=str(_gerar_uuid()),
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
    return GanhoResponse.model_validate(transacao)


def listar_ganhos(
    db: Session,
    usuario_id: str,
    data_inicio: date | None = None,
    data_fim: date | None = None,
) -> list[GanhoResponse]:
    """
    Lista ganhos (receitas) do usuário.

    Filtro opcional por intervalo de datas.
    """
    from sqlalchemy import and_

    query = (
        db.query(Transacao)
        .join(Categoria, Transacao.categoria_id == Categoria.id)
        .filter(
            Transacao.usuario_id == usuario_id,
            Categoria.natureza == "receita",
        )
    )

    if data_inicio:
        query = query.filter(Transacao.data_transacao >= data_inicio)
    if data_fim:
        query = query.filter(Transacao.data_transacao <= data_fim)

    transacoes = query.order_by(Transacao.data_transacao.desc()).all()
    return [GanhoResponse.model_validate(t) for t in transacoes]


def atualizar_ganho(
    db: Session,
    usuario_id: str,
    ganho_id: str,
    dados: GanhoUpdate,
) -> GanhoResponse:
    """
    Atualiza parcialmente um ganho existente do usuário.
    """
    transacao = (
        db.query(Transacao)
        .filter(Transacao.id == ganho_id, Transacao.usuario_id == usuario_id)
        .first()
    )
    if not transacao:
        raise ValueError("Ganho não encontrado para este usuário.")

    if dados.conta_id is not None:
        _assert_mesma_conta_do_usuario(db, usuario_id, dados.conta_id)
        transacao.conta_id = dados.conta_id
    if dados.categoria_id is not None:
        _assert_categoria_receita(db, dados.categoria_id)
        transacao.categoria_id = dados.categoria_id
    if dados.valor is not None:
        transacao.valor = float(dados.valor)
    if dados.data_transacao is not None:
        transacao.data_transacao = dados.data_transacao
    if dados.descricao is not None:
        transacao.descricao = dados.descricao

    db.commit()
    db.refresh(transacao)
    return GanhoResponse.model_validate(transacao)


def remover_ganho(db: Session, usuario_id: str, ganho_id: str) -> None:
    """
    Remove um ganho do usuário.
    """
    transacao = (
        db.query(Transacao)
        .filter(Transacao.id == ganho_id, Transacao.usuario_id == usuario_id)
        .first()
    )
    if not transacao:
        raise ValueError("Ganho não encontrado para este usuário.")

    db.delete(transacao)
    db.commit()


def _gerar_uuid() -> str:
    import uuid

    return str(uuid.uuid4())

