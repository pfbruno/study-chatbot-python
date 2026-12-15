"""Database configuration without import-time connections or secrets in errors."""
import os
from urllib.parse import urlsplit


def _validate_url(value: str, name: str) -> str:
    if not value:
        raise RuntimeError(f"{name} não configurada.")
    try:
        parsed = urlsplit(value)
        valid = parsed.scheme in {"postgres", "postgresql"} and bool(parsed.hostname)
    except ValueError:
        valid = False
    if not valid:
        raise RuntimeError(f"{name} deve conter uma URL PostgreSQL válida.")
    return value


def database_url() -> str:
    return _validate_url(os.getenv("DATABASE_URL", "").strip(), "DATABASE_URL")


def migration_url() -> str:
    direct = os.getenv("DATABASE_URL_UNPOOLED", "").strip()
    url = _validate_url(direct, "DATABASE_URL_UNPOOLED") if direct else database_url()
    if "-pooler" in (urlsplit(url).hostname or ""):
        raise RuntimeError("Configure DATABASE_URL_UNPOOLED com uma conexão direta para migrações.")
    return url
