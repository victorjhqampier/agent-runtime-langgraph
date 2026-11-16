from Infrastructure.DynamoDbInfrastruture.DynamoDbStartingEnum import AwsDynamoDB
import os
from Domain.Containers.DependencyInjection.CoreServices import CoreServices as Services
from Infrastructure.DynamoDbInfrastruture.Queries.CapabilityQueryInfra import CapabilityQueryInfra
from Runtime.Ports.IAgentCapabilityQueryPort import IAgentCapabilityQueryPort

class DynamoDbSetting():
    @staticmethod
    def add_services() -> None:
        Services.add_singleton_instance(AwsDynamoDB(os.environ.get("AWS_REGION", "us-east-1")))
        Services.add_singleton_factory(IAgentCapabilityQueryPort, CapabilityQueryInfra)