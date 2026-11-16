from Infrastructure.Llms.Internals.ChatLlmModelDefinition import ChatLlmModelDefinition
from Infrastructure.Llms.LocalChatLlm.LocalChatLlmStarting import LocalChatLlmStarting
from Infrastructure.Llms.Internals.IChatLlmStrategy import IChatLlmStrategy
from Runtime.Adapters.ChatLlmReqAdapter import ChatLlmReqAdapter
from langchain_core.messages import AIMessage
from langchain_ollama import ChatOllama


class InvokeLocalChatCommand(IChatLlmStrategy):
    """Invokes a local Ollama model through LangChain."""

    def __init__(self, starting: LocalChatLlmStarting) -> None:
        self._starting = starting

    @property
    def provider_key(self) -> str:
        return "LOCAL"

    async def invoke_async(self, session_id: str, definition: ChatLlmModelDefinition, request: ChatLlmReqAdapter) -> AIMessage:
        model = ChatOllama(
            model=definition.model_id,
            base_url=self._starting.base_url,
            temperature=request.temperature,
            num_predict=request.max_tokens,
            client_kwargs={"timeout": self._starting.timeout_seconds},
        )
        runnable = model.bind_tools(request.tools) if request.tools else model
        response = await runnable.ainvoke(request.messages, config=request.config)
        if not isinstance(response, AIMessage):
            raise TypeError(f"Local chat invocation returned {type(response).__name__}, expected AIMessage")
        return response
