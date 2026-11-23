from Infrastructure.Llms.Internals.IChatLlmStrategy import IChatLlmStrategy


class ChatLlmStrategyRegistry:
    """Provider strategy registry and resolver used by the LLM entrypoint."""

    def __init__(self, strategies: list[IChatLlmStrategy]) -> None:
        self._strategies: dict[str, IChatLlmStrategy] = {}
        for strategy in strategies:
            provider_key = strategy.provider_key.strip().upper()
            if not provider_key:
                raise ValueError("Chat LLM provider strategy key cannot be empty")
            if provider_key in self._strategies:
                raise ValueError(f"Chat LLM provider strategy is duplicated: {provider_key}")
            self._strategies[provider_key] = strategy

    def get(self, provider_key: str) -> IChatLlmStrategy:
        normalized_provider_key = provider_key.strip().upper()
        if not normalized_provider_key:
            raise LookupError("Chat LLM provider strategy is not registered: empty provider key")
        strategy = self._strategies.get(normalized_provider_key)
        if strategy is None:
            raise LookupError(f"Chat LLM provider strategy is not registered: {normalized_provider_key}")
        return strategy
