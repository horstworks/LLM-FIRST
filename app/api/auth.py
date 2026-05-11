from pathlib import Path

from fastapi import APIRouter, Depends, Form, HTTPException, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.templating import Jinja2Templates
from pydantic import EmailStr
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import verificar_token
from app.schemas.auth_schema import LoginRequest, RegisterRequest, TokenResponse, UserResponse
from app.services import auth_service

_TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"
templates = Jinja2Templates(directory=str(_TEMPLATES_DIR))
http_bearer = HTTPBearer(auto_error=False)

router = APIRouter(prefix="/auth", tags=["Autenticação"])


def _get_token_from_request(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None,
) -> str:
    """Obtém token JWT do header Authorization ou do cookie (para navegador após login-form)."""
    if credentials:
        return credentials.credentials
    return request.cookies.get("access_token", "") or ""


@router.get("/registro-form", include_in_schema=False)
def registro_form(request: Request):
    """
    Página simples de cadastro de usuário (HTML).
    Usada apenas para testes manuais da aplicação.
    """
    return templates.TemplateResponse(
        "auth_registro.html",
        {"request": request, "app_name": "Gerenciador Financeiro"},
    )


@router.get("/login-form", include_in_schema=False)
def login_form(request: Request):
    """
    Página simples de login de usuário (HTML).
    Usada apenas para testes manuais da aplicação.
    """
    return templates.TemplateResponse(
        "auth_login.html",
        {"request": request, "app_name": "Gerenciador Financeiro"},
    )


@router.post("/login-form", include_in_schema=False)
def login_form_submit(
    request: Request,
    email: EmailStr = Form(...),
    senha: str = Form(...),
    db: Session = Depends(get_db),
):
    """
    Processa o login vindo do formulário HTML e redireciona para o dashboard.
    Mantém `/auth/login` como endpoint JSON para uso via API.
    """
    dados = LoginRequest(email=email, senha=senha)
    token = auth_service.autenticar_usuario(db, dados.email, dados.senha)
    if not token:
        # Reapresenta a página de login com erro
        return templates.TemplateResponse(
            "auth_login.html",
            {
                "request": request,
                "app_name": "Gerenciador Financeiro",
                "error": "E-mail ou senha incorretos.",
            },
            status_code=status.HTTP_401_UNAUTHORIZED,
        )

    payload = verificar_token(token)
    usuario = auth_service.buscar_usuario_por_id(db, payload.get("sub", ""))
    nome_usuario = usuario.nome if usuario else "usuario"

    from fastapi.responses import RedirectResponse

    response = RedirectResponse(
        url=f"/dashboard/{nome_usuario}",
        status_code=status.HTTP_303_SEE_OTHER,
    )
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        samesite="lax",
        max_age=30 * 60,  # 30 minutos (ACCESS_TOKEN_EXPIRE_MINUTES)
        path="/",
    )
    return response


@router.get("/logout", include_in_schema=False)
def logout():
    """Limpa o cookie de token e redireciona para a página de login."""
    from fastapi.responses import RedirectResponse

    response = RedirectResponse(url="/auth/login-form", status_code=status.HTTP_302_FOUND)
    response.delete_cookie(key="access_token", path="/")
    return response


@router.get("/login", include_in_schema=False)
def login_get_redirect():
    """
    Compatibilidade para quem acessa /auth/login via navegador.
    Redireciona para o formulário HTML de login.
    """
    from fastapi.responses import RedirectResponse

    return RedirectResponse(url="/auth/login-form", status_code=status.HTTP_307_TEMPORARY_REDIRECT)


@router.post("/login", response_model=TokenResponse)
def login(dados: LoginRequest, db: Session = Depends(get_db)):
    """
    Autentica um usuário e retorna um token JWT.
    Delega toda a lógica para auth_service.
    """
    token = auth_service.autenticar_usuario(db, dados.email, dados.senha)
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-mail ou senha incorretos.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return TokenResponse(access_token=token)


@router.post(
    "/registro",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    include_in_schema=False,
)
def registro(
    nome: str = Form(...),
    email: EmailStr = Form(...),
    senha: str = Form(...),
    foto_perfil: str | None = Form(None),
    db: Session = Depends(get_db),
):
    """
    Cadastra um novo usuário.
    Aceita dados enviados via formulário HTML (application/x-www-form-urlencoded)
    e delega toda a lógica para auth_service.
    """
    dados = RegisterRequest(nome=nome, email=email, senha=senha, foto_perfil=foto_perfil)
    try:
        usuario = auth_service.registrar_usuario(db, dados)
        # Após cadastro via formulário HTML, redireciona para a página de login
        from fastapi.responses import RedirectResponse

        return RedirectResponse(url="/auth/login-form", status_code=status.HTTP_303_SEE_OTHER)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))


@router.get("/me", response_model=UserResponse)
def me(token: str, db: Session = Depends(get_db)):
    """
    Retorna os dados do usuário autenticado.
    Exemplo básico — em produção usar Depends() com get_current_user.
    """
    payload = verificar_token(token)
    if not payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido.")
    usuario = auth_service.buscar_usuario_por_id(db, payload.get("sub", ""))
    if not usuario:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuário não encontrado.")
    from app.schemas.auth_schema import UserResponse
    return UserResponse.model_validate(usuario)


async def get_current_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(http_bearer),
    db: Session = Depends(get_db),
) -> UserResponse:
    """
    Dependency de autenticação para rotas protegidas.

    Aceita token via:
    - Authorization: Bearer <token> (API/clients)
    - Cookie access_token (navegador após login-form)
    """
    token = _get_token_from_request(request, credentials)
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido.")
    payload = verificar_token(token)
    if not payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido.")
    usuario = auth_service.buscar_usuario_por_id(db, payload.get("sub", ""))
    if not usuario:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuário não encontrado.")
    return UserResponse.model_validate(usuario)

