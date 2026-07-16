import logging
from typing import Any

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.schemas.error import ErrorResponse

logger = logging.getLogger("app.errors")


class EmailDeliveryError(Exception):
    """Raised when contact notifications could not be delivered."""


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        _: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=ErrorResponse(
                error="validation_error",
                message="Ошибка валидации запроса.",
                details=jsonable_encoder(exc.errors()),
            ).model_dump(),
        )

    @app.exception_handler(HTTPException)
    async def http_exception_handler(_: Request, exc: HTTPException) -> JSONResponse:
        details: list[dict[str, Any]] | None = None
        if isinstance(exc.detail, list):
            details = exc.detail

        message = (
            exc.detail if isinstance(exc.detail, str) else "Ошибка обработки запроса."
        )

        return JSONResponse(
            status_code=exc.status_code,
            content=ErrorResponse(
                error="http_error",
                message=message,
                details=details,
            ).model_dump(),
        )

    @app.exception_handler(EmailDeliveryError)
    async def email_delivery_exception_handler(
        _: Request,
        exc: EmailDeliveryError,
    ) -> JSONResponse:
        logger.error("Email delivery failed: %s", exc)
        return JSONResponse(
            status_code=status.HTTP_502_BAD_GATEWAY,
            content=ErrorResponse(
                error="email_delivery_failed",
                message=(
                    "Не удалось отправить уведомления. "
                    "Попробуйте повторить запрос позже."
                ),
            ).model_dump(),
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(
        request: Request,
        exc: Exception,
    ) -> JSONResponse:
        logger.exception(
            "Unhandled exception on %s %s", request.method, request.url.path
        )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponse(
                error="internal_server_error",
                message="Внутренняя ошибка сервера.",
            ).model_dump(),
        )
