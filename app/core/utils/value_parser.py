class ValueParser:
    @staticmethod
    def parse_csv(value: str | None, default: list[str]) -> list[str]:
        if not value:
            return default
        return [item.strip() for item in value.split(",") if item.strip()]

    @staticmethod
    def parse_bool(value: str | None, default: bool) -> bool:
        if value is None:
            return default
        return value.strip().lower() in {"1", "true", "yes", "on"}
