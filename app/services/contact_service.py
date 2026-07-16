from dataclasses import dataclass
from uuid import uuid4

from app.repositories.metrics_repository import MetricsRepository
from app.schemas.contact import ContactRequest
from app.services.ai_service import AIAnalysisResult, AIService
from app.services.email_service import EmailService
from app.services.rate_limit_service import RateLimitService


@dataclass(frozen=True, slots=True)
class ContactProcessingResult:
    request_id: str
    ai_result: AIAnalysisResult


class ContactService:
    def __init__(
        self,
        *,
        ai_service: AIService,
        email_service: EmailService,
        rate_limit_service: RateLimitService,
        metrics_repository: MetricsRepository,
    ):
        self._ai_service = ai_service
        self._email_service = email_service
        self._rate_limit_service = rate_limit_service
        self._metrics_repository = metrics_repository

    def process_contact_request(
        self,
        *,
        payload: ContactRequest,
        client_ip: str,
    ) -> ContactProcessingResult:
        self._metrics_repository.increment("total_requests")
        self._rate_limit_service.ensure_request_allowed(
            key=f"{client_ip}:{payload.email.lower()}",
        )

        ai_result = self._ai_service.analyze_contact(
            name=payload.name,
            comment=payload.comment,
        )
        if ai_result.provider_status == "fallback":
            self._metrics_repository.increment("ai_fallbacks")

        email_sent = self._email_service.send_contact_notifications(
            user_name=payload.name,
            user_email=payload.email,
            user_phone=payload.phone,
            comment=payload.comment,
            auto_reply=ai_result.auto_reply,
            inquiry_type=ai_result.inquiry_type,
            sentiment=ai_result.sentiment,
        )
        if not email_sent:
            self._metrics_repository.increment("email_failures")

        self._metrics_repository.increment("successful_requests")

        return ContactProcessingResult(
            request_id=str(uuid4()),
            ai_result=ai_result,
        )

    def register_rate_limit_failure(self) -> None:
        self._metrics_repository.increment("rate_limited_requests")
