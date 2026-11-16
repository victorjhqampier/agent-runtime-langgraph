from abc import ABC, abstractmethod

from Domain.Entities.Deprecated.EvidenceEntity import EvidenceEntity
from Domain.Entities.Deprecated.IncidentEntity import IncidentEntity


class IEvidenceQuery(ABC):
    @abstractmethod
    async def retrieve_async(self, incident: IncidentEntity) -> list[EvidenceEntity]:
        pass
