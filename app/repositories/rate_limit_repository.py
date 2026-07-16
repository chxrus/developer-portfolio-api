from time import time

from app.repositories.json_file_repository import JsonFileRepository


class RateLimitRepository:
    def __init__(self, repository: JsonFileRepository):
        self._repository = repository

    def register_attempts(
        self,
        keys: tuple[str, ...],
        window_seconds: int,
    ) -> dict[str, int]:
        now = int(time())
        threshold = now - window_seconds

        def updater(payload: dict[str, list[int]]) -> dict[str, list[int]]:
            for key in keys:
                attempts = payload.get(key, [])
                filtered_attempts = [
                    attempt for attempt in attempts if attempt > threshold
                ]
                filtered_attempts.append(now)
                payload[key] = filtered_attempts
            return payload

        updated_payload = self._repository.update(default={}, updater=updater)
        return {key: len(updated_payload[key]) for key in keys}
