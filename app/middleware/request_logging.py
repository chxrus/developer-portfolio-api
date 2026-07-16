import logging
import time

from fastapi import FastAPI, Request

logger = logging.getLogger("app.request")


def register_request_logging_middleware(app: FastAPI) -> None:
    @app.middleware("http")
    async def request_logging_middleware(request: Request, call_next):
        started_at = time.perf_counter()
        response = None

        try:
            response = await call_next(request)
            return response
        finally:
            duration_ms = round((time.perf_counter() - started_at) * 1000, 2)
            client_ip = request.client.host if request.client else "unknown"
            status_code = response.status_code if response is not None else 500

            logger.info(
                "%s %s %s %sms ip=%s",
                request.method,
                request.url.path,
                status_code,
                duration_ms,
                client_ip,
            )
