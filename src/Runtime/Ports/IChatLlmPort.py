from abc import ABC, abstractmethod
from Runtime.Adapters.ChatLlmReqAdapter import ChatLlmReqAdapter
from langchain_core.messages import AIMessage

class IChatLlmPort(ABC):

    @abstractmethod
    async def invoke_async(self, session_id: str, model: str, request: ChatLlmReqAdapter) -> AIMessage:
        """
        Ejecuta una inferencia conversacional.

        Args:
            session_id: Identificador de la sesión o identificador del usuario, dejar traza en logs.
            model: Modelo que debe utilizarse.
            request: Mensajes, parámetros de generación, herramientas y configuración de ejecución.

        Returns:
            AIMessage: Respuesta del modelo, incluyendo contenido,
            llamadas a herramientas y metadatos disponibles.
        """

        ...