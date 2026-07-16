from typing import Any

from pydantic import BaseModel, Field


class ErrorResponse(BaseModel):
    error: str = Field(..., examples=["validation_error"])
    message: str = Field(..., examples=["Ошибка валидации запроса."])
    details: list[dict[str, Any]] | None = Field(default=None)
