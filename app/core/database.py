from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings

# Engine — conexão com o banco (MySQL via mysql+mysqlconnector)
engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,  # loga queries SQL apenas em desenvolvimento
    pool_pre_ping=True,  # evita conexões quebradas (comum em MySQL)
    pool_size=settings.DB_POOL_SIZE,
    max_overflow=settings.DB_MAX_OVERFLOW,
    pool_recycle=settings.DB_POOL_RECYCLE,
)

# SessionLocal — fábrica de sessões. Use sempre via get_db()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """
    Classe base para todos os models ORM do projeto.
    Todo model em models/ deve herdar desta classe.
    """
    pass


# Import all models so they're registered with SQLAlchemy
# This MUST come after Base is defined
import app.models  # noqa: F401


def get_db() -> Generator[Session, None, None]:
    """
    Dependency injection do FastAPI para sessão do banco.

    Uso em api/:
        db: Session = Depends(get_db)

    NUNCA instancie SessionLocal() diretamente em outros módulos.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

