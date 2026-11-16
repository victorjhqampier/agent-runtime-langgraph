from Domain.Containers.DependencyInjection.CoreServices import CoreServices as Services
from Infrastructure.Llms.BedrockChatLlm.BedrockChatLlmSetting import BedrockChatLlmSetting
from Infrastructure.Llms.BedrockChatLlm.Collections.BedrockChatLlmModelCollection import BedrockChatLlmModelCollection
from Infrastructure.Llms.BedrockChatLlm.Commands.InvokeBedrockChatCommand import InvokeBedrockChatCommand
from Infrastructure.Llms.Internals.ChatLlmModelCatalog import ChatLlmModelCatalog
from Infrastructure.Llms.Internals.ChatLlmStrategyRegistry import ChatLlmStrategyRegistry
from Infrastructure.Llms.EntrypointChatLlm import EntrypointChatLlm
from Infrastructure.Llms.LocalChatLlm.Collections.LocalChatLlmModelCollection import LocalChatLlmModelCollection
from Infrastructure.Llms.LocalChatLlm.Commands.InvokeLocalChatCommand import InvokeLocalChatCommand
from Infrastructure.Llms.LocalChatLlm.LocalChatLlmSetting import LocalChatLlmSetting
from Infrastructure.Llms.OpenAiChatLlm.Collections.OpenAiChatLlmModelCollection import OpenAiChatLlmModelCollection
from Infrastructure.Llms.OpenAiChatLlm.Commands.InvokeOpenAiChatCommand import InvokeOpenAiChatCommand
from Infrastructure.Llms.OpenAiChatLlm.OpenAiChatLlmSetting import OpenAiChatLlmSetting
from Runtime.Ports.IChatLlmPort import IChatLlmPort

# ********************************************************************************************************
# * Copyright © 2026 Arify Labs - All rights reserved.
# *
# * Info                  : Entrypoint for Chat LLM.
# *
# * By                    : Victor Jhampier Caxi Maquera
# * Email/Mobile/Phone    : victorjhampier@gmail.com | 968991*14
# *
# * Creation date         : 01/01/2026
# *
# **********************************************************************************************************


class EntrypointChatLlmSetting:
    """Composition point for every configured chat-model provider."""

    @classmethod
    def add_services(cls) -> None:
        def create_port() -> IChatLlmPort:
            models = ChatLlmModelCatalog(
                [
                    BedrockChatLlmModelCollection(),
                    OpenAiChatLlmModelCollection(),
                    LocalChatLlmModelCollection(),
                ]
            )
            strategies = ChatLlmStrategyRegistry(
                [
                    InvokeBedrockChatCommand(BedrockChatLlmSetting.create_starting()),
                    InvokeOpenAiChatCommand(OpenAiChatLlmSetting.create_starting()),
                    InvokeLocalChatCommand(LocalChatLlmSetting.create_starting()),
                ]
            )
            return EntrypointChatLlm(models, strategies)

        Services.add_singleton_factory(IChatLlmPort, create_port)
