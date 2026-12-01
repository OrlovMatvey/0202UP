"""Модуль за зависимостей FastAPI"""
import time
from collections.abc import Iterator

from fastapi import Depends, Request
from redis import Redis
from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from src.common import CurrentUserModel
from src.config import settings
from src.exceptions import RateLimitExceeded, UnauthorizedError
from src.security import create_access_token, decode_token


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


redis_client = Redis.from_url(settings.REDIS_URL, decode_responses=True)


def get_redis() -> Redis:
    return redis_client


def is_authenticated(
    request: Request,
    db: Session = Depends(get_db),
    redis: Redis = Depends(get_redis)
) -> str:
    """Зависимость для проверки наличия токенов

    Args:
        request (Request): Тело запроса.
        db (Session, optional): Объект сессии БД.

    Raises:
        UnauthorizedError: Требуется авторизация.

    Returns:
        str: Access_token(Новый или из cookie)
    """
    from src.auth import UserTokenData
    access_token = request.cookies.get("access_token")
    refresh_token = request.cookies.get("refresh_token")
    if access_token:
        token_data = decode_token(access_token)
        if token_data:
            jti = token_data.get("jti")
            revoked_token = redis.exists(f"blacklist:{jti}")
            if not revoked_token:
                return access_token
            else:
                return "Неправильна"
    if refresh_token:
        token_data = decode_token(refresh_token)
        if token_data:
            user_id = token_data["sub"]
            db_token = db.scalar(select(UserTokenData).where(
                UserTokenData.user_id == token_data.get("sub"),
                UserTokenData.token == refresh_token
            ))
            if db_token:
                new_access_token = create_access_token({"sub": user_id})
                request.state.new_access_token = new_access_token
                return new_access_token

    raise UnauthorizedError()


def get_current_user(
    request: Request,
    access_token: str = Depends(is_authenticated),
    db: Session = Depends(get_db)
) -> CurrentUserModel:
    """Зависимость для получения текущего пользователя

    Args:
        request (Request): Тело запроса.
        access_token (str, optional): Access token из зависимости.
        db (Session, optional): Объект сессии в БД.

    Returns:
        CurrentUserModel: Текущий пользователь
    """
    from src.auth import UserData
    user_id = (decode_token(access_token))["sub"]
    user_object = db.scalar(select(UserData).where(UserData.id == user_id))
    user_object = CurrentUserModel.model_validate(user_object)

    request.state.user = user_object

    return user_object


LIMIT = 10
WINDOW_SECONDS = 60


def rate_limited(
        current_user: CurrentUserModel = Depends(get_current_user),
        redis: Redis = Depends(get_redis)
        ) -> None:
    current_window = int(time.time() // WINDOW_SECONDS)
    key = f"rate_limit:{current_user.id}:{current_window}"
    with redis.pipeline() as pipe:
        pipe.incr(key)
        pipe.expire(key, WINDOW_SECONDS)
        request_count, _ = pipe.execute()
    if request_count > LIMIT:
        print(request_count)
        raise RateLimitExceeded
