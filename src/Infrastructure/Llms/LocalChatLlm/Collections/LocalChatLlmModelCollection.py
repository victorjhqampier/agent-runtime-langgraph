from Infrastructure.Llms.Internals.ChatLlmModelDefinition import ChatLlmModelDefinition


class LocalChatLlmModelCollection:
    """Locally served Ollama models enabled for this deployment."""

    def list_models(self) -> list[ChatLlmModelDefinition]:
        return [
            ChatLlmModelDefinition("LOCAL_LLAMA_3_1_8B", "LOCAL", "llama3.1:8b"),
            ChatLlmModelDefinition("LOCAL_QWEN_3_8B", "LOCAL", "qwen3:8b"),
        ]
