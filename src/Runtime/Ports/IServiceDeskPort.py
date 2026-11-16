from abc import ABC, abstractmethod

from Domain.Entities.TicketEntity import TicketEntity
from Domain.Entities.UserEntity import UserEntity
from Runtime.Adapters.ServiceDeskRespAdapter import ServiceDeskRespAdapter


class IServiceDeskPort(ABC):
    """
    Contrato universal para interactuar con sistemas de ServiceDesk.
    """

    @abstractmethod
    async def register_async(self, user: UserEntity, request: TicketEntity) -> ServiceDeskRespAdapter:
        """
        Registra un nuevo ticket en el sistema de ServiceDesk.

        Args:
            user: Usuario que solicita el registro del ticket.
            request: Información necesaria para crear el ticket.

        Returns:
            ServiceDeskRespAdapter: Resultado de la operación,
            incluyendo el identificador del ticket cuando
            el registro se completa correctamente.
        """
        ...

    @abstractmethod
    async def retrieve_async(self, ticket_id: str) -> TicketEntity | None:
        """
        Recupera un ticket mediante su identificador.

        Args:
            ticket_id: Identificador del ticket en el ServiceDesk.

        Returns:
            TicketEntity | None: Información normalizada del ticket
            o None cuando no existe.
        """
        ...

    @abstractmethod
    async def update_async(self, ticket_id: str, request: TicketEntity) -> ServiceDeskRespAdapter:
        """
        Actualiza la información de un ticket existente.

        Args:
            ticket_id: Identificador del ticket que será actualizado.
            request: Información del ticket que debe actualizarse.

        Returns:
            ServiceDeskResponse: Resultado de la actualización.
        """
        ...