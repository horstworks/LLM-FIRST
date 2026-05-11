from pathlib import Path
import sys

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

# Garante que o diretório raiz (que contém a pasta `app/`) esteja no sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from app.core.config import settings
from app.api import auth, categorias, contas, dashboard, ganhos, gastos

app = FastAPI(
    title=settings.APP_NAME,
    description="Projeto gerado com LLM-First Architecture",
    version="0.1.0",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
)

# Templates Jinja2
templates = Jinja2Templates(directory="app/templates")

# Arquivos estáticos
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Routers — registre aqui todos os routers da api/
app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(ganhos.router, prefix="/api")
app.include_router(gastos.router, prefix="/api")
app.include_router(contas.router, prefix="/api")
app.include_router(categorias.router, prefix="/api")


@app.get("/", include_in_schema=False)
def index(request: Request):
    """
    Página inicial da aplicação.
    """
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "app_name": "Gerenciador Financeiro"},
    )


@app.get("/health")
async def health():
    return {"status": "ok", "app": settings.APP_NAME}


if __name__ == "__main__":
    # Execução local recomendada:
    #   python -m uvicorn app.main:app --reload
    #
    # Também funciona:
    #   python app/main.py
    import uvicorn

    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)

