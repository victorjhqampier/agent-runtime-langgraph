import os
from Domain.Containers.DependencyInjection.CoreServices import CoreServices as Services
from Infrastructure.Llms.BedrockChatLlm.BedrockChatLlmStarting import BedrockChatLlmStarting

class BedrockChatLlmSetting:
    @classmethod
    def add_services(cls) -> None:
        Services.add_singleton_instance(BedrockChatLlmStarting(os.environ.get("AWS_REGION", "us-east-1")))