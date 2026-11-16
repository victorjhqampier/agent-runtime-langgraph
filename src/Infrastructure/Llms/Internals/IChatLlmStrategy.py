from abc import ABC, abstractmethod

from Infrastructure.Llms.Internals.ChatLlmModelDefinition import ChatLlmModelDefinition
from Runtime.Adapters.ChatLlmReqAdapter import ChatLlmReqAdapter
from langchain_core.messages import AIMessage


class IChatLlmStrategy(ABC):
    """Provider-specific LangChain invocation strategy."""

    @property
    @abstractmethod
    def provider_key(self) -> str: ...

    @abstractmethod
    async def invoke_async(self, session_id: str, definition: ChatLlmModelDefinition, request: ChatLlmReqAdapter) -> AIMessage: ...
