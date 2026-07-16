from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from starlette.middleware.cors import CORSMiddleware

from app.core.dotenv import load_env_file
from app.core.utils.value_parser import ValueParser

BASE_DIR = Path(__file__).resolve().parent.parent.parent


@dataclass(frozen=True, slots=True)
class Settings:
    app_name: str
    app_version: str
    environment: str
    debug: bool
    host: str
    port: int
    log_level: str
    log_dir: Path
    log_file: Path
    data_dir: Path
    cors_allow_origins: list[str]
    cors_allow_methods: list[str]
    cors_allow_headers: list[str]
    cors_allow_credentials: bool
    cors_middleware_class: type[CORSMiddleware] = CORSMiddleware

    @classmethod
    def from_env(
        cls,
        env: dict[str, str],
        base_dir: Path,
    ) -> "Settings":
        environment = env.get("APP_ENV", "development")
        log_dir = base_dir / env.get("LOG_DIR", "storage/logs")

        return cls(
            app_name=env.get("APP_NAME", "API лендинга разработчика"),
            app_version=env.get("APP_VERSION", "0.1.0"),
            environment=environment,
            debug=ValueParser.parse_bool(
                env.get("APP_DEBUG"),
                default=environment != "production",
            ),
            host=env.get("APP_HOST", "0.0.0.0"),
            port=int(env.get("APP_PORT", "8000")),
            log_level=env.get("LOG_LEVEL", "INFO").upper(),
            log_dir=log_dir,
            log_file=log_dir / env.get("LOG_FILE", "app.log"),
            data_dir=base_dir / env.get("DATA_DIR", "storage/data"),
            cors_allow_origins=ValueParser.parse_csv(
                env.get("CORS_ALLOW_ORIGINS"),
                default=["http://localhost:3000", "http://127.0.0.1:3000"],
            ),
            cors_allow_methods=ValueParser.parse_csv(
                env.get("CORS_ALLOW_METHODS"),
                default=["GET", "POST", "OPTIONS"],
            ),
            cors_allow_headers=ValueParser.parse_csv(
                env.get("CORS_ALLOW_HEADERS"),
                default=["Authorization", "Content-Type"],
            ),
            cors_allow_credentials=ValueParser.parse_bool(
                env.get("CORS_ALLOW_CREDENTIALS"),
                default=True,
            ),
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    env = load_env_file(BASE_DIR / ".env")
    return Settings.from_env(env=env, base_dir=BASE_DIR)
