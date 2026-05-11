from pathlib import Path

from fastapi import APIRouter, Depends, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.core.database import get_db

_TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"
templates = Jinja2Templates(directory=str(_TEMPLATES_DIR))

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/{nome_usuario}", include_in_schema=False)
def dashboard_home(
    request: Request,
    nome_usuario: str,
    db: Session = Depends(get_db),  # reservado para uso futuro pelos services/
):
    """
    Página principal do dashboard do usuário.

    IMPORTANTE:
    - Esta rota é apenas apresentação (HTML).
    - Os dados de negócio virão, futuramente, de services/ via APIs REST.
    """
    # Por enquanto usamos apenas o nome do usuário para personalizar a tela.
    return templates.TemplateResponse(
        "dashboard_home.html",
        {
            "request": request,
            "app_name": "Gerenciador Financeiro",
            "nome_usuario": nome_usuario,
        },
    )

