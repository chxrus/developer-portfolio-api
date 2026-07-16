import re
from typing import Literal

from pydantic import BaseModel, Field, field_validator

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
INQUIRY_TYPES = ("job", "project", "consulting", "other")
InquiryType = Literal["job", "project", "consulting", "other"]


class ContactRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100, examples=["Иван Петров"])
    phone: str = Field(
        ...,
        min_length=7,
        max_length=30,
        examples=["+7 999 123-45-67"],
    )
    email: str = Field(..., max_length=254, examples=["ivan@example.com"])
    comment: str = Field(
        ...,
        min_length=10,
        max_length=2000,
        examples=["Хочу обсудить разработку backend-части проекта."],
    )

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        normalized_value = " ".join(value.split())
        if len(normalized_value) < 2:
            raise ValueError("Имя должно содержать не менее 2 символов.")
        return normalized_value

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        allowed_characters = set("0123456789+() -")
        normalized_value = value.strip()
        if not normalized_value:
            raise ValueError("Телефон обязателен.")
        if any(character not in allowed_characters for character in normalized_value):
            raise ValueError("Телефон содержит недопустимые символы.")
        digits_count = sum(character.isdigit() for character in normalized_value)
        if digits_count < 7:
            raise ValueError("Телефон должен содержать не менее 7 цифр.")
        return normalized_value

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        normalized_value = value.strip().lower()
        if not EMAIL_PATTERN.match(normalized_value):
            raise ValueError("Email имеет некорректный формат.")
        return normalized_value

    @field_validator("comment")
    @classmethod
    def validate_comment(cls, value: str) -> str:
        normalized_value = value.strip()
        if len(normalized_value) < 10:
            raise ValueError("Комментарий должен содержать не менее 10 символов.")
        return normalized_value


class ContactAIResult(BaseModel):
    sentiment: Literal["positive", "neutral", "negative"]
    inquiry_type: InquiryType
    auto_reply: str
    provider_status: Literal["success", "fallback"]


class ContactResponse(BaseModel):
    status: Literal["accepted"]
    message: str
    request_id: str
    ai: ContactAIResult


class ContactProcessingResult(BaseModel):
    request_id: str
    ai_result: ContactAIResult
