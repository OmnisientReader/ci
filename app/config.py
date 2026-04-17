from __future__ import annotations

import os
from urllib.parse import quote_plus


def build_database_url_from_env(env: dict[str, str] | None = None) -> str:
    """Build database URL from environment variables.

    Priority:
    1. DATABASE_URL if explicitly provided.
    2. PostgreSQL URL assembled from DB_* variables when DB_HOST exists.
    3. Local SQLite fallback for easy run without Docker.
    """
    env = env or os.environ

    if env.get("DATABASE_URL"):
        return env["DATABASE_URL"]

    if env.get("DB_HOST"):
        user = quote_plus(env.get("DB_USER", "postgres"))
        password = quote_plus(env.get("DB_PASSWORD", "postgres"))
        host = env.get("DB_HOST", "db")
        port = env.get("DB_PORT", "5432")
        name = env.get("DB_NAME", "task_tracker")
        return f"postgresql+psycopg://{user}:{password}@{host}:{port}/{name}"

    return env.get("SQLITE_PATH", "sqlite:///./task_tracker.db")
