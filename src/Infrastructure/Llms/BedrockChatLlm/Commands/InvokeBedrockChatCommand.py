from Infrastructure.Llms.Internals.ChatLlmModelDefinition import ChatLlmModelDefinition
from Infrastructure.Llms.Internals.IChatLlmStrategy import IChatLlmStrategy
from Infrastructure.Llms.BedrockChatLlm.BedrockChatLlmStarting import BedrockChatLlmStarting
from Runtime.Adapters.ChatLlmReqAdapter import ChatLlmReqAdapter
from langchain_aws import ChatBedrockConverse
from langchain_core.messages import AIMessage


class InvokeBedrockChatCommand(IChatLlmStrategy):
    """Invokes Bedrock through LangChain's Converse integration."""

    def __init__(self, starting: BedrockChatLlmStarting) -> None:
        self._starting = starting

    @property
    def provider_key(self) -> str:
        return "BEDROCK"

    async def invoke_async(self, session_id: str, definition: ChatLlmModelDefinition, request: ChatLlmReqAdapter) -> AIMessage:
        model = ChatBedrockConverse(
            model=definition.model_id,
            region_name=self._starting.region_name,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
            timeout=self._starting.timeout_seconds,
            max_retries=self._starting.max_retries,
        )
        runnable = model.bind_tools(request.tools) if request.tools else model
        response = await runnable.ainvoke(request.messages, config=request.config)
        if not isinstance(response, AIMessage):
            raise TypeError(f"Bedrock chat invocation returned {type(response).__name__}, expected AIMessage")
        return response
