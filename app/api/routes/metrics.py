from fastapi import APIRouter, status

from app.core.config import get_settings
from app.repositories.json_file_repository import JsonFileRepository
from app.repositories.metrics_repository import MetricsRepository
from app.schemas.metrics import MetricsResponse

router = APIRouter(tags=["Метрики"])


@router.get(
    "/metrics",
    response_model=MetricsResponse,
    status_code=status.HTTP_200_OK,
    summary="Получить агрегированную статистику обращений",
)
async def get_metrics() -> MetricsResponse:
    settings = get_settings()
    metrics_repository = MetricsRepository(
        JsonFileRepository(settings.metrics_file),
    )
    metrics = metrics_repository.get_metrics()
    return MetricsResponse(**metrics)
