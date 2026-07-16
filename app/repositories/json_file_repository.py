import json
import os
import threading
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from copy import deepcopy
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any, TypeVar

from filelock import FileLock

T = TypeVar("T")


class JsonFileRepository:
    _thread_lock = threading.Lock()

    def __init__(self, file_path: Path):
        self._file_path = file_path
        self._lock_path = file_path.with_suffix(f"{file_path.suffix}.lock")
        self._file_lock = FileLock(self._lock_path)

    def read(self, default: Any) -> Any:
        with self._locked():
            if not self._file_path.exists():
                return deepcopy(default)
            with self._file_path.open("r", encoding="utf-8") as file:
                return json.load(file)

    def write(self, payload: Any) -> None:
        with self._locked():
            self._write_atomically(payload)

    def update(self, default: T, updater: Callable[[T], T]) -> T:
        with self._locked():
            if self._file_path.exists():
                with self._file_path.open("r", encoding="utf-8") as file:
                    payload = json.load(file)
            else:
                payload = deepcopy(default)

            updated_payload = updater(payload)
            self._write_atomically(updated_payload)
            return updated_payload

    @contextmanager
    def _locked(self) -> Iterator[None]:
        self._file_path.parent.mkdir(parents=True, exist_ok=True)
        with self._thread_lock:
            with self._file_lock:
                yield

    def _write_atomically(self, payload: Any) -> None:
        temporary_path: Path | None = None
        try:
            with NamedTemporaryFile(
                "w",
                encoding="utf-8",
                dir=self._file_path.parent,
                prefix=f".{self._file_path.name}.",
                delete=False,
            ) as temporary_file:
                temporary_path = Path(temporary_file.name)
                json.dump(payload, temporary_file, ensure_ascii=False, indent=2)
                temporary_file.flush()
                os.fsync(temporary_file.fileno())

            os.replace(temporary_path, self._file_path)
        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)
