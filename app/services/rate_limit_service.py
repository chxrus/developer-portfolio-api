from fastapi import HTTPException, status

from app.repositories.rate_limit_repository import RateLimitRepository


class RateLimitService:
    def __init__(
        self,
        repository: RateLimitRepository,
        *,
        max_requests: int,
        window_seconds: int,
    ):
        self._repository = repository
        self._max_requests = max_requests
        self._window_seconds = window_seconds

    def ensure_request_allowed(self, *, client_ip: str, email: str) -> None:
        attempts_by_key = self._repository.register_attempts(
            keys=(f"ip:{client_ip}", f"email:{email.lower()}"),
            window_seconds=self._window_seconds,
        )

        if any(
            attempts_count > self._max_requests
            for attempts_count in attempts_by_key.values()
        ):
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Превышен лимит обращений. Попробуйте позже.",
            )
