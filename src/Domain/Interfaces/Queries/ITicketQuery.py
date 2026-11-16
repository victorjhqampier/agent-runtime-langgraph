from abc import ABC, abstractmethod

from Domain.Entities.Deprecated.TicketEntity import TicketEntity


class ITicketQuery(ABC):
    @abstractmethod
    async def get_by_idempotency_async(self, idempotency_key: str) -> TicketEntity | None:
        pass
