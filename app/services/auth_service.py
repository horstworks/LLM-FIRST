from sqlalchemy.orm import Session

from app.core.security import criar_token, hash_senha, verificar_senha
from app.models.usuario import Usuario
from app.schemas.auth_schema import RegisterRequest, UserResponse


# ── Regras de negócio documentadas ───────────────────────────────────────────
# - E-mail deve ser único no sistema
# - Senha é armazenada apenas como hash bcrypt — nunca em texto plano
# - Token gerado com expiração definida em core/config.py
# - Cada usuário só enxerga seus próprios dados financeiros (regra geral futura)
# ─────────────────────────────────────────────────────────────────────────────


def autenticar_usuario(db: Session, email: str, senha: str) -> str | None:
    """
    Valida credenciais e retorna um token JWT se válidas.
    Retorna None se e-mail não encontrado ou senha incorreta.

    NÃO lança HTTPException — isso é responsabilidade de api/.
    """
    usuario = db.query(Usuario).filter(Usuario.email == email).first()
    if not usuario:
        return None
    if not verificar_senha(senha, usuario.senha_hash):
        return None
    return criar_token({"sub": usuario.id, "email": usuario.email})


def registrar_usuario(db: Session, dados: RegisterRequest) -> UserResponse:
    """
    Cadastra um novo usuário.
    Lança ValueError se o e-mail já estiver em uso.

    NÃO lança HTTPException — isso é responsabilidade de api/.
    """
    existente = db.query(Usuario).filter(Usuario.email == dados.email).first()
    if existente:
        raise ValueError(f"E-mail '{dados.email}' já está cadastrado.")

    usuario = Usuario(
        nome=dados.nome,
        email=dados.email,
        senha_hash=hash_senha(dados.senha),
        foto_perfil=dados.foto_perfil,
    )
    db.add(usuario)
    db.commit()
    db.refresh(usuario)
    return UserResponse.model_validate(usuario)


def buscar_usuario_por_id(db: Session, usuario_id: str) -> Usuario | None:
    """Busca um usuário pelo ID. Retorna None se não encontrado."""
    return db.query(Usuario).filter(Usuario.id == usuario_id).first()

