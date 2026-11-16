from threading import RLock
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
        self._models: dict[tuple[str, float | None, int | None], ChatOllama] = {}
        self._models_lock = RLock()

    @property
    def provider_key(self) -> str:
        return "LOCAL"

    def __get_model(self, definition: ChatLlmModelDefinition, request: ChatLlmReqAdapter) -> ChatOllama:
        cache_key = (definition.model_id, request.temperature, request.max_tokens)
        with self._models_lock:
            model = self._models.get(cache_key)
            if model is None:
                model = ChatOllama(
                    model=definition.model_id,
                    base_url=self._starting.base_url,
                    temperature=request.temperature,
                    num_predict=request.max_tokens,
                    client_kwargs={"timeout": self._starting.timeout_seconds},
                )
                self._models[cache_key] = model
            return model

    async def invoke_async(self, session_id: str, definition: ChatLlmModelDefinition, request: ChatLlmReqAdapter) -> AIMessage:
        model = self.__get_model(definition, request)
        runnable = model.bind_tools(request.tools) if request.tools else model
        response = await runnable.ainvoke(request.messages, config=request.config)

        if not isinstance(response, AIMessage):
            raise TypeError(f"Local chat invocation returned {type(response).__name__}, expected AIMessage. UserId: {session_id}")
        
        return response
