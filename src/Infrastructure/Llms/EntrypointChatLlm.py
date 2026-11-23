from Runtime.Adapters.ChatLlmReqAdapter import ChatLlmReqAdapter
from Runtime.Ports.IChatLlmPort import IChatLlmPort
from langchain_core.messages import AIMessage
from Infrastructure.Llms.Internals.ChatLlmStrategyRegistry import ChatLlmStrategyRegistry
from Domain.Entities.LlmEntity import LlmEntity


class EntrypointChatLlm(IChatLlmPort):
    """Technical facade that resolves externally configured models to provider strategies."""

    def __init__(self, strategies: ChatLlmStrategyRegistry) -> None:
        self._strategies = strategies

    async def invoke_async(self, thread_id: str, llm: LlmEntity, request: ChatLlmReqAdapter) -> AIMessage:

        normalized_thread_id = thread_id.strip()

        if not normalized_thread_id:
            raise ValueError("Chat LLM thread ID is required")

        if request.config is None:
            raise ValueError(f"Chat LLM RunnableConfig is required for thread_id: {normalized_thread_id}")

        configurable = request.config.get("configurable")
        configured_thread_id = configurable.get("thread_id") if configurable else None

        if configured_thread_id != normalized_thread_id:
            raise ValueError(f"Chat LLM thread ID does not match RunnableConfig: {normalized_thread_id}")

        if not llm.enabled:
            raise ValueError(f"Chat LLM configuration is disabled: {llm.key}")

        if not llm.model_id.strip():
            raise ValueError(f"Chat LLM model ID is required: {llm.key}")

        strategy = self._strategies.get(llm.provider_key.strip().upper())

        return await strategy.invoke_async(normalized_thread_id, llm, request)
