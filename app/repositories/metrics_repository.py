from app.repositories.json_file_repository import JsonFileRepository


class MetricsRepository:
    def __init__(self, repository: JsonFileRepository):
        self._repository = repository

    def get_metrics(self) -> dict[str, int]:
        return self._repository.read(default=self._default_metrics())

    def increment(self, field_name: str) -> None:
        def updater(metrics: dict[str, int]) -> dict[str, int]:
            metrics[field_name] = metrics.get(field_name, 0) + 1
            return metrics

        self._repository.update(
            default=self._default_metrics(),
            updater=updater,
        )

    @staticmethod
    def _default_metrics() -> dict[str, int]:
        return {
            "total_requests": 0,
            "successful_requests": 0,
            "rate_limited_requests": 0,
            "ai_fallbacks": 0,
            "email_failures": 0,
        }
