# 0202UP
SECRET_KEY=EInoAJ3uquBciyfYq3miigQKMQrKhYIRHi1oIzW92Vy4KVEsEOJiSIguOajEv3Qz 
ALGORITHM=HS256 
ACCESS_TOKEN_EXPIRE_MINUTES=30 
REFRESH_TOKEN_EXPIRE_DAYS=7
DB_URL="mssql+pyodbc://@localhost/DataBase?driver=ODBC+Driver+18+for+SQL+Server&TrustServerCertificate=yes"
MASTER_URL="mssql+pyodbc://@localhost/master?driver=ODBC+Driver+18+for+SQL+Server&TrustServerCertificate=yes"
DB_NAME = "DataBase"
REDIS_URL="redis://localhost:6379/0"
docker run -d --name my-redis -p 6379:6379 redis:7-alpine       