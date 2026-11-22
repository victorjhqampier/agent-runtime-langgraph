from abc import ABC, abstractmethod

from Domain.Entities.RagEntity import RagEntity
from Runtime.Adapters.RagReqAdapter import RagReqAdapter
from Runtime.Adapters.RagRespAdapter import RagRespAdapter


class IRagStrategy(ABC):
    """Provider-specific strategy for retrieving RAG evidence."""

    @property
    @abstractmethod
    def provider_key(self) -> str: ...

    @abstractmethod
    async def retrieve_async(self, session_id: str, rag: RagEntity, request: RagReqAdapter) -> RagRespAdapter: ...
