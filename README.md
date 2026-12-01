# 0202UP
SECRET_KEY=EInoAJ3uquBciyfYq3miigQKMQrKhYIRHi1oIzW92Vy4KVEsEOJiSIguOajEv3Qz 
ALGORITHM=HS256 
ACCESS_TOKEN_EXPIRE_MINUTES=30 
REFRESH_TOKEN_EXPIRE_DAYS=7
DB_URL="mssql+pyodbc://@localhost/DataBase?driver=ODBC+Driver+18+for+SQL+Server&TrustServerCertificate=yes"
MASTER_URL="mssql+pyodbc://@localhost/master?driver=ODBC+Driver+18+for+SQL+Server&TrustServerCertificate=yes"
DB_NAME = "DataBase"
REDIS_URL="redis://localhost:6379/0"

import time

import redis

r = redis.Redis(decode_responses=True)

def is_rate_limited(user_id: str, limit: int = 10, window_seconds: int = 60) -> bool:
    # Формируем ключ, привязанный к текущему временному окну
    current_window = int(time.time() // window_seconds)
    key = f"rate_limit:{user_id}:{current_window}"
    
    # Используем pipeline для атомарности и экономии сетевых запросов
    pipe = r.pipeline()
    pipe.incr(key)
    pipe.expire(key, window_seconds)
    request_count, _ = pipe.execute()
    