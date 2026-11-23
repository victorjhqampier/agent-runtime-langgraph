from abc import ABC, abstractmethod
from Runtime.Adapters.ChatLlmReqAdapter import ChatLlmReqAdapter
from Domain.Entities.LlmEntity import LlmEntity
from langchain_core.messages import AIMessage


class IChatLlmPort(ABC):
    @abstractmethod
    async def invoke_async(self, thread_id: str, llm: LlmEntity, request: ChatLlmReqAdapter) -> AIMessage:
        """
        Ejecuta una inferencia conversacional.

        Args:
            thread_id: Identificador estable del hilo LangGraph y del checkpoint.
            llm: Modelo que debe utilizarse.
            request: Mensajes, parámetros de generación, herramientas y configuración de ejecución.

        Returns:
            AIMessage: Respuesta del modelo, incluyendo contenido,
            llamadas a herramientas y metadatos disponibles.
        """

        ...
