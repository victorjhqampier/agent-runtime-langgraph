from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ChromaStarting:
    host: str | None = None
    port: int | None = None
    persist_directory: str | None = None
    tenant: str = "default_tenant"
    database: str = "default_database"
    max_attempts: int = 3
    retry_delay_seconds: float = 0.2
