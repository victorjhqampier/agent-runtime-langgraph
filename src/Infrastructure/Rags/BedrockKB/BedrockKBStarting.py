from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class BedrockKBStarting:
    region_name: str
    connect_timeout_seconds: int = 5
    read_timeout_seconds: int = 30
    max_attempts: int = 3
    max_pool_connections: int = 50
