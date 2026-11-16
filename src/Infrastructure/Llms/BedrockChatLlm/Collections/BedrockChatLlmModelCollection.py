from Infrastructure.Llms.Internals.ChatLlmModelDefinition import ChatLlmModelDefinition


class BedrockChatLlmModelCollection:
    """Bedrock-hosted chat models available to this deployment."""

    def list_models(self) -> list[ChatLlmModelDefinition]:
        return [
            ChatLlmModelDefinition("BEDROCK_NOVA_MICRO", "BEDROCK", "amazon.nova-micro-v1:0"),
            ChatLlmModelDefinition("BEDROCK_NOVA_LITE", "BEDROCK", "amazon.nova-lite-v1:0"),
            ChatLlmModelDefinition("BEDROCK_NOVA_PRO", "BEDROCK", "amazon.nova-pro-v1:0"),
            ChatLlmModelDefinition("BEDROCK_GPT_OSS_20B", "BEDROCK", "openai.gpt-oss-20b-1:0"),
            ChatLlmModelDefinition("BEDROCK_GPT_OSS_120B", "BEDROCK", "openai.gpt-oss-120b-1:0"),
            ChatLlmModelDefinition("BEDROCK_CLAUDE_HAIKU", "BEDROCK", "anthropic.claude-haiku-4-5-20251001-v1:0"),
        ]
