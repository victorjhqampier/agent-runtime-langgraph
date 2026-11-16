import os
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class OpenAiChatLlmStarting:
    api_key: str | None
    base_url: str | None
    timeout_seconds: int
    max_retries: int

    @classmethod
    def from_environment(cls) -> "OpenAiChatLlmStarting":
        return cls(
            api_key=os.environ.get("OPENAI_API_KEY"),
            base_url=os.environ.get("OPENAI_BASE_URL"),
            timeout_seconds=int(os.environ.get("RUNTIME_OPENAI_LLM_TIMEOUT_SECONDS", "30")),
            max_retries=int(os.environ.get("RUNTIME_OPENAI_LLM_MAX_RETRIES", "2")),
        )
