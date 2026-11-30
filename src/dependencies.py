"""Модуль за зависимостей FastAPI"""
from collections.abc import Iterator

from sqlalchemy.orm import Session, sessionmaker


def get_db() -> Iterator[Session]:
    """Зависимость для создания сессии БД

    Yields:
        Iterator[Session]: Объект сессии БД
    """
    from src.database import engine
    session = sessionmaker(engine)
    try:
        db = session()
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
