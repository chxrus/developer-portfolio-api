import json
import logging
from dataclasses import dataclass
from urllib import error, request

from app.core.config import Settings

logger = logging.getLogger("app.ai")


@dataclass(frozen=True, slots=True)
class AIAnalysisResult:
    sentiment: str
    inquiry_type: str
    auto_reply: str
    provider_status: str


class AIService:
    def __init__(self, settings: Settings):
        self._settings = settings

    def analyze_contact(self, name: str, comment: str) -> AIAnalysisResult:
        if not self._settings.ai_enabled or not self._settings.ai_api_key:
            return self._fallback_result(name=name)

        payload = {
            "model": self._settings.ai_model,
            "response_format": {"type": "json_object"},
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "Ты анализируешь обращения с сайта разработчика. "
                        "Верни JSON c полями sentiment, inquiry_type, auto_reply. "
                        "sentiment: positive|neutral|negative."
                    ),
                },
                {
                    "role": "user",
                    "content": f"Имя: {name}\nСообщение: {comment}",
                },
            ],
        }

        http_request = request.Request(
            self._settings.ai_base_url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self._settings.ai_api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )

        try:
            with request.urlopen(
                http_request,
                timeout=self._settings.ai_timeout_seconds,
            ) as response:
                raw_payload = json.loads(response.read().decode("utf-8"))
                content = raw_payload["choices"][0]["message"]["content"]
                parsed_content = json.loads(content)

                return AIAnalysisResult(
                    sentiment=parsed_content.get("sentiment", "neutral"),
                    inquiry_type=parsed_content.get("inquiry_type", "other"),
                    auto_reply=parsed_content.get(
                        "auto_reply",
                        self._build_default_reply(name=name),
                    ),
                    provider_status="success",
                )
        except (KeyError, ValueError, error.URLError, TimeoutError) as exc:
            logger.warning("AI analysis fallback triggered: %s", exc)
            return self._fallback_result(name=name)

    @staticmethod
    def _build_default_reply(name: str) -> str:
        return (
            f"{name}, спасибо за обращение. Я получил ваше сообщение и "
            "вернусь с ответом после просмотра деталей."
        )

    def _fallback_result(self, name: str) -> AIAnalysisResult:
        return AIAnalysisResult(
            sentiment="neutral",
            inquiry_type="other",
            auto_reply=self._build_default_reply(name=name),
            provider_status="fallback",
        )
