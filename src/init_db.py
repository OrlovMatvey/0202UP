"""Модуль создания таблиц в БД"""
from sqlalchemy import Engine, create_engine, text

import src.auth
from src.config import settings
from src.database import Base, engine


def init_database(
    db_name: str = settings.DB_NAME,
    target_engine: Engine = engine,
):
    """Функция создания БД и таблиц"""

    master_engine = create_engine(
        settings.MASTER_URL, isolation_level="AUTOCOMMIT"
    )

    check_query = text(
        f"SELECT database_id FROM sys.databases WHERE name = '{db_name}'"
    )

    with master_engine.connect() as conn:
        db_exists = conn.scalar(check_query)

        if not db_exists:
            conn.execute(text(f"CREATE DATABASE [{db_name}]"))
            print("DataBase successful created")
        else:
            print("DataBase already exists")

    master_engine.dispose()

    Base.metadata.create_all(target_engine)
    print("Tables successful created")


if __name__ == "__main__":
    init_database()
