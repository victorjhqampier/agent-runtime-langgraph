from Domain.Containers.DependencyInjection.CoreServices import CoreServices as Services
from Infrastructure.Http.FakeApiServiceDeskInfra.Queries.FakeApiCommand import FakeApiCommand
from Runtime.Ports.IServiceDeskPort import IServiceDeskPort

class FakeApiServiceDeskSetting:
    @classmethod
    def add_services(self) -> None:
        Services.add_singleton_dependency(IServiceDeskPort, FakeApiCommand)