from Domain.Containers.MemoryEvents.MicroserviceCallMemoryQueue import MicroserviceCallMemoryQueue
from Domain.Entities.TicketEntity import TicketEntity
from Domain.Entities.UserEntity import UserEntity
from Infrastructure.Http.FakeApiServiceDeskInfra.FakeApiServiceDeskStartting import FakeApiServiceDeskStartting
from Infrastructure.Http.HttpClientHelper.Entities.HttpResponseEntity import HttpResponseEntity
from Infrastructure.Http.HttpClientHelper.HttpClientBuilder import HttpClientBuilder
from Infrastructure.Http.HttpClientHelper.HttpClientConnector import HttpClientConnector
from Infrastructure.InfrastructureLogger import InfrastructureLogger
from Domain.Containers.DependencyInjection.CoreServices import CoreServices as Services
from Runtime.Adapters.ServiceDeskRespAdapter import ServiceDeskRespAdapter
from Runtime.Ports.IServiceDeskPort import IServiceDeskPort


class FakeApiCommand(IServiceDeskPort):
    def __init__(self) -> None:
        self._queue: MicroserviceCallMemoryQueue = Services.get_instance(MicroserviceCallMemoryQueue)
        self._http_connector: HttpClientConnector = Services.get_instance(HttpClientConnector)
        self._logger = InfrastructureLogger.set_logger().getChild(self.__class__.__name__)

    async def retrieve_async(self, ticket_id: str) -> TicketEntity | None:
        raise NotImplementedError("The retrieve_async method is not implemented yet.")

    async def register_async(self, user: UserEntity, request: TicketEntity) -> ServiceDeskRespAdapter:
        http_client = HttpClientBuilder(self._http_connector, self._logger)
        (
            http_client.http(FakeApiServiceDeskStartting.EXAMPLE_HOST_BASE.value)
            .endpoint(f"todos/{id}")
            .timeout(5)
            .with_memory_queue(self._queue, "FakeApiCommand.get_user_async", keyword="my_user_id")  # Solo con esto debes dejar traza
        )

        result: HttpResponseEntity = await http_client.get()

        if result.StatusCode != 200 or not result.Content:
            return None

        return ServiceDeskRespAdapter(
            userId=result.Content.get("userId", 0),
            id=result.Content.get("id", 0), 
            title=result.Content.get("title", "No Title"),
            completed=result.Content.get("completed", False)
        )   

    async def update_async(self, ticket_id: str, request: TicketEntity) -> ServiceDeskRespAdapter:
        raise NotImplementedError("The update_async method is not implemented yet.")