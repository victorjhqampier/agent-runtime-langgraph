from Domain.Interfaces.Commands.IIncidentReasoningCommand import IIncidentReasoningCommand
from Domain.Containers.DependencyInjection.CoreServices import CoreServices as Services


class OpenAiChatLlmSetting:
    @classmethod
    def add_services(cls) -> None:
        settings = OpenAiChatLlmSettings()
        if settings.provider != "OPENAI_CHAT":
            raise ValueError("RUNTIME_LLM_PROVIDER must be OPENAI_CHAT for OpenAiChatLlmSetting")
        command = InvokeOpenAiChatLlmCommand(settings)
        Services.add_singleton_instance(command)
