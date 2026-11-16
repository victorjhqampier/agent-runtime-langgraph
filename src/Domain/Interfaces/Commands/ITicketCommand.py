from abc import ABC, abstractmethod

from Domain.Entities.Deprecated.IncidentEntity import IncidentEntity
from Domain.Entities.Deprecated.TicketEntity import TicketEntity


class ITicketCommand(ABC):
    @abstractmethod
    async def create_async(self, incident: IncidentEntity, idempotency_key: str) -> TicketEntity:
        pass
