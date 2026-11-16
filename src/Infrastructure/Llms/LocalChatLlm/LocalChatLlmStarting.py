import os
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class LocalChatLlmStarting:
    base_url: str
    timeout_seconds: int

    @classmethod
    def from_environment(cls) -> "LocalChatLlmStarting":
        return cls(
            base_url=os.environ.get("LOCAL_LLM_BASE_URL", "http://localhost:11434"),
            timeout_seconds=int(os.environ.get("RUNTIME_LOCAL_LLM_TIMEOUT_SECONDS", "30")),
        )
