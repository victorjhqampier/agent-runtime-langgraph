from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class BedrockChatLlmStarting:
    """Technical Bedrock configuration consumed by the LangChain strategy."""

    region_name: str
    timeout_seconds: int = 30
    max_retries: int = 2
