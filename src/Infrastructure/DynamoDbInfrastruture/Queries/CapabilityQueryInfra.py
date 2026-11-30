from Domain.Entities.AgentToolEntity import AgentToolEntity
from Domain.Containers.DependencyInjection.CoreServices import CoreServices as Services
from Infrastructure.DynamoDbInfrastruture.DynamoDbStartingEnum import AwsDynamoDB
from Infrastructure.InfrastructureLogger import InfrastructureLogger
from Runtime.Ports.IAgentCapabilityQueryPort import IAgentCapabilityQueryPort


class CapabilityQueryInfra(IAgentCapabilityQueryPort):
    def __init__(self) -> None:
        database = Services.get_instance(AwsDynamoDB)
        self._db = database.get_client()
        self._logger = InfrastructureLogger.set_logger().getChild(self.__class__.__name__)

    async def get_capabilities_async(self, profile_keys: list[str]) -> list[AgentToolEntity]:
        raise NotImplementedError("Method get_capabilities_async is not implemented yet.")

    async def get_tools_async(self, profile_keys: list[str], capability: str, sub_agent_key: str) -> list[AgentToolEntity]:
        raise NotImplementedError("Method get_tools_async is not implemented yet.")
