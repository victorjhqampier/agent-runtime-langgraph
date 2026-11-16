from threading import RLock

from Infrastructure.Llms.Internals.ChatLlmModelDefinition import ChatLlmModelDefinition
from Infrastructure.Llms.OpenAiChatLlm.OpenAiChatLlmStarting import OpenAiChatLlmStarting
from Infrastructure.Llms.Internals.IChatLlmStrategy import IChatLlmStrategy
from Runtime.Adapters.ChatLlmReqAdapter import ChatLlmReqAdapter
from langchain_core.messages import AIMessage
from langchain_openai import ChatOpenAI

class InvokeOpenAiChatCommand(IChatLlmStrategy):
    """Invokes OpenAI through its LangChain chat-model integration."""

    def __init__(self, starting: OpenAiChatLlmStarting) -> None:
        self._starting = starting
        self._models: dict[tuple[str, float | None, int | None], ChatOpenAI] = {}
        self._models_lock = RLock()

    @property
    def provider_key(self) -> str:
        return "OPENAI"

    def __get_model(self, definition: ChatLlmModelDefinition, request: ChatLlmReqAdapter) -> ChatOpenAI:
        cache_key = (definition.model_id, request.temperature, request.max_tokens)
        with self._models_lock:
            model = self._models.get(cache_key)
            if model is None:
                model = ChatOpenAI(
                    model=definition.model_id,
                    api_key=self._starting.api_key,
                    base_url=self._starting.base_url,
                    temperature=request.temperature,
                    max_completion_tokens=request.max_tokens,
                    timeout=self._starting.timeout_seconds,
                    max_retries=self._starting.max_retries,
                )
                self._models[cache_key] = model
            return model

    async def invoke_async(self, session_id: str, definition: ChatLlmModelDefinition, request: ChatLlmReqAdapter) -> AIMessage:
        model = self.__get_model(definition, request)
        runnable = model.bind_tools(request.tools) if request.tools else model
        response = await runnable.ainvoke(request.messages, config=request.config)

        if not isinstance(response, AIMessage):
            raise TypeError(f"OpenAI chat invocation returned {type(response).__name__}, expected AIMessage. UserId: {session_id}")
        
        return response
