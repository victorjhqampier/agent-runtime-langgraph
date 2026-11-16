from Runtime.Adapters.ChatLlmReqAdapter import ChatLlmReqAdapter
from Runtime.Ports.IChatLlmPort import IChatLlmPort
from langchain.schema import AIMessage


class EntrypointChatLlm(IChatLlmPort):
    """
    Entrypoint LLM class for handling LLM interactions.
    
    Implementa la puerto de la capa de aplicacion

    Aplica el patron de diseño strategy para elegir el proveedor de LLM adecuado según la configuración.
    """

    async def invoke_async(self, session_id: str, model: str, request: ChatLlmReqAdapter) -> AIMessage:
        # Implement the logic to invoke the appropriate LLM provider based on the strategy
        raise NotImplementedError("EntrypointLlm.invoke_async is not implemented yet.")