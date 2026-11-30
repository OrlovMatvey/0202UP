from redis import Redis

from src.config import settings

redis_client = Redis.from_url(settings.REDIS_URL, decode_responses=True)


def get_redis() -> Redis:
    """Зависимость FastAPI для получения клиента Redis."""
    return redis_client
