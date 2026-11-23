from abc import ABC, abstractmethod

from Domain.Entities.LlmEntity import LlmEntity
from Runtime.Adapters.ChatLlmReqAdapter import ChatLlmReqAdapter
from langchain_core.messages import AIMessage


class IChatLlmStrategy(ABC):
    """Provider-specific LangChain invocation strategy."""

    @property
    @abstractmethod
    def provider_key(self) -> str: ...

    @abstractmethod
    async def invoke_async(self, thread_id: str, llm: LlmEntity, request: ChatLlmReqAdapter) -> AIMessage: ...
