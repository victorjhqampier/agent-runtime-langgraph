from Runtime.Adapters.ChatLlmReqAdapter import ChatLlmReqAdapter
from Runtime.Ports.IChatLlmPort import IChatLlmPort
from langchain_core.messages import AIMessage
from Infrastructure.Llms.Internals.ChatLlmModelCatalog import ChatLlmModelCatalog
from Infrastructure.Llms.Internals.ChatLlmStrategyRegistry import ChatLlmStrategyRegistry


class EntrypointChatLlm(IChatLlmPort):
    """Technical facade that resolves catalogued models to provider strategies."""

    def __init__(self, models: ChatLlmModelCatalog, strategies: ChatLlmStrategyRegistry) -> None:
        self._models = models
        self._strategies = strategies

    async def invoke_async(self, session_id: str, model: str, request: ChatLlmReqAdapter) -> AIMessage:
        definition = self._models.get(model)
        strategy = self._strategies.get(definition.provider_key)
        return await strategy.invoke_async(session_id, definition, request)
