from Infrastructure.Llms.Internals.IChatLlmStrategy import IChatLlmStrategy


class ChatLlmStrategyRegistry:
    """Provider strategy registry and resolver used by the LLM entrypoint."""

    def __init__(self, strategies: list[IChatLlmStrategy]) -> None:
        self._strategies: dict[str, IChatLlmStrategy] = {}
        for strategy in strategies:
            if strategy.provider_key in self._strategies:
                raise ValueError(f"Chat LLM provider strategy is duplicated: {strategy.provider_key}")
            self._strategies[strategy.provider_key] = strategy

    def get(self, provider_key: str) -> IChatLlmStrategy:
        strategy = self._strategies.get(provider_key)
        if strategy is None:
            raise LookupError(f"Chat LLM provider strategy is not registered: {provider_key}")
        return strategy
