from Runtime.Adapters.RagReqAdapter import RagReqAdapter
from Runtime.Adapters.RagRespAdapter import RagRespAdapter
from Runtime.Ports.IRagPort import IRagPort
from Domain.Entities.RagEntity import RagEntity
from Infrastructure.Rags.Internals.RagStrategyRegistry import RagStrategyRegistry


class EntrypointRags(IRagPort):
    """
    Entrypoint LLM class for handling LLM interactions.

    Implementa la puerto de la capa de aplicacion

    Aplica el patron de diseño strategy para elegir el proveedor de LLM adecuado según la configuración.
    """

    def __init__(self, strategies: RagStrategyRegistry) -> None:
        self._strategies = strategies

    async def retrieve_async(self, session_id: str, rag: RagEntity, request: RagReqAdapter) -> RagRespAdapter:
        if not rag.enabled:
            raise ValueError(f"RAG configuration is disabled: {rag.key}")
        if not rag.tenant_id.strip():
            raise ValueError(f"RAG tenant is required: {rag.key}")
        if not rag.resource_key.strip():
            raise ValueError(f"RAG resource is required: {rag.key}")
        strategy = self._strategies.get(rag.provider_key.strip().upper())
        return await strategy.retrieve_async(session_id, rag, request)
