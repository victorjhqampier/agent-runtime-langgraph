from Runtime.Adapters.RagReqAdapter import RagReqAdapter
from Runtime.Adapters.RagRespAdapter import RagRespAdapter
from Runtime.Ports.IRagPort import IRagPort

class EntrypointRags(IRagPort):
    """
    Entrypoint LLM class for handling LLM interactions.
    
    Implementa la puerto de la capa de aplicacion

    Aplica el patron de diseño strategy para elegir el proveedor de LLM adecuado según la configuración.
    """

    async def retrieve_async(self, session_id: str, request: RagReqAdapter) -> RagRespAdapter:
        # Implement the logic to invoke the appropriate LLM provider based on the strategy
        raise NotImplementedError("EntrypointRags.retrieve_async is not implemented yet.")