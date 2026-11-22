from threading import RLock

from Domain.Containers.DependencyInjection.CoreServices import CoreServices as Services
from Infrastructure.Rags.BedrockKB.BedrockKBSetting import BedrockKBSetting
from Infrastructure.Rags.BedrockKB.Commands.InvokeBedrockKBCommand import InvokeBedrockKBCommand
from Infrastructure.Rags.Chroma.ChromaSetting import ChromaSetting
from Infrastructure.Rags.Chroma.Commands.InvokeChromaCommand import InvokeChromaCommand
from Infrastructure.Rags.EntrypointRags import EntrypointRags
from Infrastructure.Rags.Internals.RagStrategyRegistry import RagStrategyRegistry
from Runtime.Ports.IRagPort import IRagPort


class EntrypointRagsSetting:
    _registration_lock = RLock()
    _registered = False

    @classmethod
    def add_services(cls) -> None:
        with cls._registration_lock:
            if cls._registered:
                return

            def create_port() -> IRagPort:
                bedrock_starting = BedrockKBSetting.create_starting()
                chroma_starting = ChromaSetting.create_starting()
                return EntrypointRags(
                    RagStrategyRegistry([InvokeBedrockKBCommand(bedrock_starting), InvokeChromaCommand(chroma_starting)]),
                )

            Services.add_singleton_factory(IRagPort, create_port)
            cls._registered = True
