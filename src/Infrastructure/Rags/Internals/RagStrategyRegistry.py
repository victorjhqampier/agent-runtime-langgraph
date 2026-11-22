from Infrastructure.Rags.Internals.IRagStrategy import IRagStrategy


class RagStrategyRegistry:
    """Resolver for provider-specific RAG strategies."""

    def __init__(self, strategies: list[IRagStrategy]) -> None:
        self._strategies: dict[str, IRagStrategy] = {}
        for strategy in strategies:
            if strategy.provider_key in self._strategies:
                raise ValueError(f"RAG provider strategy is duplicated: {strategy.provider_key}")
            self._strategies[strategy.provider_key] = strategy

    def get(self, provider_key: str) -> IRagStrategy:
        strategy = self._strategies.get(provider_key)
        if strategy is None:
            raise LookupError(f"RAG provider strategy is not registered: {provider_key}")
        return strategy
