from typing import Protocol

from Infrastructure.Llms.Internals.ChatLlmModelDefinition import ChatLlmModelDefinition


class IChatLlmProviderModelCollection(Protocol):
    def list_models(self) -> list[ChatLlmModelDefinition]: ...


class ChatLlmModelCatalog:
    """Principal, versioned inventory of every chat model Infrastructure supports."""

    def __init__(self, provider_collections: list[IChatLlmProviderModelCollection]) -> None:
        self._models: dict[str, ChatLlmModelDefinition] = {}
        for provider_collection in provider_collections:
            for definition in provider_collection.list_models():
                if definition.alias in self._models:
                    raise ValueError(f"Chat LLM model alias is duplicated: {definition.alias}")
                self._models[definition.alias] = definition

    def get(self, alias: str) -> ChatLlmModelDefinition:
        definition = self._models.get(alias)
        if definition is None:
            raise LookupError(f"Chat LLM model is not registered: {alias}")
        if not definition.enabled:
            raise ValueError(f"Chat LLM model is disabled: {alias}")
        return definition

    def list_models(self) -> list[ChatLlmModelDefinition]:
        return list(self._models.values())
