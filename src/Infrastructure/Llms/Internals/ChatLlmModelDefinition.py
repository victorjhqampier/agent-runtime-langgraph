from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ChatLlmModelDefinition:
    """Technical model definition resolved exclusively by Infrastructure."""

    alias: str
    provider_key: str
    model_id: str
    enabled: bool = True
