"""Главный модуль запуска приложения"""
import uvicorn
from fastapi import Depends, FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import ValidationError
from starlette.exceptions import HTTPException as StarletteException

from src.auth import auth_router
from src.common import (
    auth_exception_handler,
    auto_set_refresh_cookies,
    general_exception_handler,
)
from src.config import settings
from src.dependencies import is_authenticated, rate_limited
from src.exceptions import AppException, UnauthorizedError

app = FastAPI()

app.add_exception_handler(StarletteException, general_exception_handler)
app.add_exception_handler(AppException, general_exception_handler)
app.add_exception_handler(UnauthorizedError, auth_exception_handler)
app.add_exception_handler(RequestValidationError, general_exception_handler)
app.add_exception_handler(ValidationError, general_exception_handler)
app.middleware("http")(auto_set_refresh_cookies)
app.mount("/static", StaticFiles(directory=settings.STATIC_DIR), name="static")
app.include_router(auth_router)


@app.get("/", dependencies=[Depends(rate_limited), Depends(is_authenticated)])
def main() -> RedirectResponse:
    """Точка входа в приложение

    Returns:
        RedirectResponse: Редирект на главную страницу
    """
    return Response(status_code=200)


if __name__ == "__main__":
    uvicorn.run("src.main:app", reload=True)
