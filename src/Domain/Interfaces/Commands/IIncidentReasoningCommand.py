import asyncio
from abc import ABC, abstractmethod

from Domain.Entities.EvidenceEntity import Evidence
from Domain.Entities.IncidentEntity import IncidentEntity
from Domain.Entities.IncidentAssessmentEntity import IncidentAssessmentEntity


class IIncidentReasoningCommand(ABC):
    @abstractmethod
    async def analyze_async(
        self, incident: IncidentEntity, conversation_history: list[dict[str, str]], instructions: str, cancellation_event: asyncio.Event | None = None
    ) -> IncidentAssessmentEntity:
        pass

    @abstractmethod
    async def generate_response_async(self, incident: IncidentEntity, evidence: list[Evidence], instructions: str, cancellation_event: asyncio.Event | None = None) -> str:
        pass
