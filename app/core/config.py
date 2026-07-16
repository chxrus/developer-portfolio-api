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
    metrics_file: Path
    rate_limit_file: Path
    rate_limit_max_requests: int
    rate_limit_window_seconds: int
    site_owner_email: str
    email_enabled: bool
    email_from: str
    smtp_host: str
    smtp_port: int
    smtp_username: str
    smtp_password: str
    smtp_use_tls: bool
    ai_enabled: bool
    ai_api_key: str
    ai_base_url: str
    ai_model: str
    ai_timeout_seconds: int
    cors_middleware_class: type[CORSMiddleware] = CORSMiddleware

    @classmethod
    def from_env(
        cls,
        env: dict[str, str],
        base_dir: Path,
    ) -> "Settings":
        environment = env.get("APP_ENV", "development")
        log_dir = base_dir / env.get("LOG_DIR", "storage/logs")
        data_dir = base_dir / env.get("DATA_DIR", "storage/data")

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
            data_dir=data_dir,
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
            metrics_file=data_dir / env.get("METRICS_FILE", "metrics.json"),
            rate_limit_file=data_dir / env.get("RATE_LIMIT_FILE", "rate_limits.json"),
            rate_limit_max_requests=int(env.get("RATE_LIMIT_MAX_REQUESTS", "5")),
            rate_limit_window_seconds=int(env.get("RATE_LIMIT_WINDOW_SECONDS", "300")),
            site_owner_email=env.get("SITE_OWNER_EMAIL", "owner@example.com"),
            email_enabled=ValueParser.parse_bool(
                env.get("EMAIL_ENABLED"),
                default=False,
            ),
            email_from=env.get("EMAIL_FROM", "no-reply@example.com"),
            smtp_host=env.get("SMTP_HOST", ""),
            smtp_port=int(env.get("SMTP_PORT", "587")),
            smtp_username=env.get("SMTP_USERNAME", ""),
            smtp_password=env.get("SMTP_PASSWORD", ""),
            smtp_use_tls=ValueParser.parse_bool(
                env.get("SMTP_USE_TLS"),
                default=True,
            ),
            ai_enabled=ValueParser.parse_bool(
                env.get("AI_ENABLED"),
                default=False,
            ),
            ai_api_key=env.get("AI_API_KEY", ""),
            ai_base_url=env.get(
                "AI_BASE_URL",
                "https://api.openai.com/v1/chat/completions",
            ),
            ai_model=env.get("AI_MODEL", "gpt-4o-mini"),
            ai_timeout_seconds=int(env.get("AI_TIMEOUT_SECONDS", "20")),
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    env = load_env_file(BASE_DIR / ".env")
    return Settings.from_env(env=env, base_dir=BASE_DIR)
