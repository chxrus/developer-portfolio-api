from pydantic import BaseModel


class MetricsResponse(BaseModel):
    total_requests: int
    successful_requests: int
    rate_limited_requests: int
    ai_fallbacks: int
    email_failures: int
