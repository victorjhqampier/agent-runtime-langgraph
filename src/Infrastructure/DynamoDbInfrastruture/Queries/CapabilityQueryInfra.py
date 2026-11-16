from Domain.Entities.CapacityEntity import CapacityEntity
from Domain.Entities.ToolEntity import ToolEntity
from Infrastructure.DynamoDbInfrastruture.DynamoDbStartingEnum import AwsDynamoDB, DynamoDbStartingEnum
from Infrastructure.InfrastructureLogger import InfrastructureLogger
from Domain.Containers.DependencyInjection.CoreServices import CoreServices as Services
from Runtime.Ports.IAgentCapabilityQueryPort import IAgentCapabilityQueryPort

class CapabilityQueryInfra (IAgentCapabilityQueryPort):
    def __init__(self) -> None:
        database = Services.get_instance(AwsDynamoDB)
        self._db = database.get_client()
        self._logger = InfrastructureLogger.set_logger().getChild(self.__class__.__name__)
        self.__table_name = DynamoDbStartingEnum.BACKENDIA_DYNAMODB_TABLE_NAME.value

    async def get_capabilities_async(self, user_profile_id: str) -> list[CapacityEntity]:
        raise NotImplementedError("Method get_capabilities_async is not implemented yet.")

    async def get_tools_async(self, user_profile_id: str, capability: str) -> list[ToolEntity]:
        raise NotImplementedError("Method get_tools_async is not implemented yet.")    
    