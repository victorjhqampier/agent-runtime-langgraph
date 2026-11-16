from Infrastructure.Llms.OpenAiChatLlm.OpenAiChatLlmStarting import OpenAiChatLlmStarting


class OpenAiChatLlmSetting:
    @classmethod
    def create_starting(cls) -> OpenAiChatLlmStarting:
        return OpenAiChatLlmStarting.from_environment()
