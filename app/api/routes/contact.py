from fastapi import APIRouter, HTTPException, Request, status

from app.core.config import get_settings
from app.repositories.json_file_repository import JsonFileRepository
from app.repositories.metrics_repository import MetricsRepository
from app.repositories.rate_limit_repository import RateLimitRepository
from app.schemas.contact import ContactRequest, ContactResponse
from app.schemas.error import ErrorResponse
from app.services.ai_service import AIService
from app.services.contact_service import ContactService
from app.services.email_service import EmailService
from app.services.rate_limit_service import RateLimitService

router = APIRouter(tags=["Обращения"])


def _build_contact_service() -> ContactService:
    settings = get_settings()
    metrics_repository = MetricsRepository(
        JsonFileRepository(settings.metrics_file),
    )
    rate_limit_repository = RateLimitRepository(
        JsonFileRepository(settings.rate_limit_file),
    )

    return ContactService(
        ai_service=AIService(settings),
        email_service=EmailService(settings),
        rate_limit_service=RateLimitService(
            rate_limit_repository,
            max_requests=settings.rate_limit_max_requests,
            window_seconds=settings.rate_limit_window_seconds,
        ),
        metrics_repository=metrics_repository,
    )


@router.post(
    "/contact",
    response_model=ContactResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Отправить обращение через форму обратной связи",
    responses={
        status.HTTP_429_TOO_MANY_REQUESTS: {
            "model": ErrorResponse,
            "description": "Превышен лимит обращений.",
        },
        status.HTTP_502_BAD_GATEWAY: {
            "model": ErrorResponse,
            "description": "Не удалось отправить email-уведомления.",
        },
    },
)
def create_contact_request(
    payload: ContactRequest,
    request: Request,
) -> ContactResponse:
    contact_service = _build_contact_service()
    client_ip = request.client.host if request.client else "unknown"

    try:
        result = contact_service.process_contact_request(
            payload=payload,
            client_ip=client_ip,
        )
    except HTTPException as exc:
        if exc.status_code == status.HTTP_429_TOO_MANY_REQUESTS:
            contact_service.register_rate_limit_failure()
        raise

    return ContactResponse(
        status="accepted",
        message="Обращение принято в обработку.",
        request_id=result.request_id,
        ai=result.ai_result,
    )
