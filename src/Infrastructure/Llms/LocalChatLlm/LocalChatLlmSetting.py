from Infrastructure.Llms.LocalChatLlm.LocalChatLlmStarting import LocalChatLlmStarting


class LocalChatLlmSetting:
    @classmethod
    def create_starting(cls) -> LocalChatLlmStarting:
        return LocalChatLlmStarting.from_environment()
