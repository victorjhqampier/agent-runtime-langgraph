from threading import RLock

from Domain.Containers.DependencyInjection.CoreServices import CoreServices as Services
from Infrastructure.Llms.BedrockChatLlm.BedrockChatLlmSetting import BedrockChatLlmSetting
from Infrastructure.Llms.BedrockChatLlm.Commands.InvokeBedrockChatCommand import InvokeBedrockChatCommand
from Infrastructure.Llms.Internals.ChatLlmStrategyRegistry import ChatLlmStrategyRegistry
from Infrastructure.Llms.EntrypointChatLlm import EntrypointChatLlm
from Infrastructure.Llms.LocalChatLlm.Commands.InvokeLocalChatCommand import InvokeLocalChatCommand
from Infrastructure.Llms.LocalChatLlm.LocalChatLlmSetting import LocalChatLlmSetting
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

    _registration_lock = RLock()
    _registered = False

    @classmethod
    def add_services(cls) -> None:
        with cls._registration_lock:
            if cls._registered:
                return

            def create_port() -> IChatLlmPort:
                strategies = ChatLlmStrategyRegistry(
                    [
                        InvokeBedrockChatCommand(BedrockChatLlmSetting.create_starting()),
                        InvokeOpenAiChatCommand(OpenAiChatLlmSetting.create_starting()),
                        InvokeLocalChatCommand(LocalChatLlmSetting.create_starting()),
                    ]
                )
                return EntrypointChatLlm(strategies)

            Services.add_singleton_factory(IChatLlmPort, create_port)
            cls._registered = True
