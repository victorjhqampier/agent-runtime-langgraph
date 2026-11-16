from Infrastructure.Llms.Internals.ChatLlmModelDefinition import ChatLlmModelDefinition


class OpenAiChatLlmModelCollection:
    """OpenAI chat models enabled for direct invocation."""

    def list_models(self) -> list[ChatLlmModelDefinition]:
        return [
            ChatLlmModelDefinition("OPENAI_GPT_5_MINI", "OPENAI", "gpt-5-mini"),
        ]
