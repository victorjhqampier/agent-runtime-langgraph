from abc import ABC, abstractmethod

from Domain.Entities.EvidenceEntity import EvidenceEntity
from Domain.Entities.IncidentEntity import IncidentEntity


class IEvidenceQuery(ABC):
    @abstractmethod
    async def retrieve_async(self, incident: IncidentEntity) -> list[EvidenceEntity]:
        pass
