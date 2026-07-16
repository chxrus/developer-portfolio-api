from copy import deepcopy
import json
import threading
from pathlib import Path
from typing import Any, Callable, TypeVar

T = TypeVar("T")


class JsonFileRepository:
    _lock = threading.Lock()

    def __init__(self, file_path: Path):
        self._file_path = file_path

    def read(self, default: Any) -> Any:
        if not self._file_path.exists():
            return deepcopy(default)

        with self._lock:
            with self._file_path.open("r", encoding="utf-8") as file:
                return json.load(file)

    def write(self, payload: Any) -> None:
        self._file_path.parent.mkdir(parents=True, exist_ok=True)

        with self._lock:
            with self._file_path.open("w", encoding="utf-8") as file:
                json.dump(payload, file, ensure_ascii=False, indent=2)

    def update(self, default: T, updater: Callable[[T], T]) -> T:
        self._file_path.parent.mkdir(parents=True, exist_ok=True)

        with self._lock:
            if self._file_path.exists():
                with self._file_path.open("r", encoding="utf-8") as file:
                    payload = json.load(file)
            else:
                payload = deepcopy(default)

            updated_payload = updater(payload)

            with self._file_path.open("w", encoding="utf-8") as file:
                json.dump(updated_payload, file, ensure_ascii=False, indent=2)

            return updated_payload
