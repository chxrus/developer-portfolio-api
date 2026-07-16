from collections.abc import Iterable
from pathlib import Path


def load_env_file(path: Path) -> dict[str, str]:
    if not path.exists():
        return dict(_iter_existing_environment())

    values = dict(_iter_existing_environment())
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        values.setdefault(key.strip(), value.strip().strip("'\""))

    return values


def _iter_existing_environment() -> Iterable[tuple[str, str]]:
    from os import environ

    return environ.items()
