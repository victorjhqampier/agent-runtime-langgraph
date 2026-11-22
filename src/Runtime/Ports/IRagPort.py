from abc import ABC, abstractmethod

from Domain.Entities.RagEntity import RagEntity
from Runtime.Adapters.RagReqAdapter import RagReqAdapter
from Runtime.Adapters.RagRespAdapter import RagRespAdapter


class IRagPort(ABC):
    """
    Contrato universal para consultar motores RAG existentes.

    La implementación puede utilizar Amazon Bedrock Knowledge Bases,
    Chroma, servicios HTTP u otros proveedores.

    El puerto no conoce la tecnología ni administra la indexación.
    """

    @abstractmethod
    async def retrieve_async(self, session_id: str, rag: RagEntity, request: RagReqAdapter) -> RagRespAdapter:
        """
        Recupera información relevante desde un motor RAG.

        Args:
            session_id: Identificador utilizado para correlacionar la consulta con la sesión del agente.
            rag: Información del RAG a consultar.
            request: Consulta, cantidad máxima de resultados y filtros.

        Returns:
            RagRespAdapter: Documentos recuperados y metadatos independientes del proveedor.
        """
        ...
