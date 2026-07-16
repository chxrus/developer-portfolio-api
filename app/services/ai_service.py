import json
import logging
from urllib import error, request

from pydantic import ValidationError

from app.core.config import Settings
from app.schemas.contact import INQUIRY_TYPES, ContactAIResult

logger = logging.getLogger("app.ai")


class AIService:
    def __init__(self, settings: Settings):
        self._settings = settings

    def analyze_contact(self, name: str, comment: str) -> ContactAIResult:
        if not self._settings.ai_enabled or not self._settings.ai_api_key:
            return self._fallback_result(name=name)

        payload = {
            "model": self._settings.ai_model,
            "response_format": {
                "type": "json_schema",
                "json_schema": {
                    "name": "contact_analysis",
                    "strict": True,
                    "schema": {
                        "type": "object",
                        "properties": {
                            "sentiment": {
                                "type": "string",
                                "enum": ["positive", "neutral", "negative"],
                            },
                            "inquiry_type": {
                                "type": "string",
                                "enum": list(INQUIRY_TYPES),
                            },
                            "auto_reply": {
                                "type": "string",
                            },
                        },
                        "required": [
                            "sentiment",
                            "inquiry_type",
                            "auto_reply",
                        ],
                        "additionalProperties": False,
                    },
                },
            },
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "Ты анализируешь обращения с сайта разработчика. "
                        "Определи тональность обращения, тип запроса и подготовь "
                        "краткий вежливый ответ пользователю на русском языке."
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

                return ContactAIResult.model_validate(
                    {
                        **parsed_content,
                        "provider_status": "success",
                    }
                )
        except (
            IndexError,
            KeyError,
            TypeError,
            ValueError,
            ValidationError,
            error.URLError,
            TimeoutError,
        ) as exc:
            logger.warning("AI analysis fallback triggered: %s", exc)
            return self._fallback_result(name=name)

    @staticmethod
    def _build_default_reply(name: str) -> str:
        return (
            f"{name}, спасибо за обращение. Я получил ваше сообщение и "
            "вернусь с ответом после просмотра деталей."
        )

    def _fallback_result(self, name: str) -> ContactAIResult:
        return ContactAIResult(
            sentiment="neutral",
            inquiry_type="other",
            auto_reply=self._build_default_reply(name=name),
            provider_status="fallback",
        )
