from abc import ABC, abstractmethod

from Domain.Entities.IncidentEntity import IncidentEntity
from Domain.Entities.TicketEntity import TicketEntity


class ITicketCommand(ABC):
    @abstractmethod
    async def create_async(self, incident: IncidentEntity, idempotency_key: str) -> TicketEntity:
        pass
