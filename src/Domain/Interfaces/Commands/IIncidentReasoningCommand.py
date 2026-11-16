import asyncio
from abc import ABC, abstractmethod

from Domain.Entities.Deprecated.EvidenceEntity import EvidenceEntity
from Domain.Entities.Deprecated.IncidentEntity import IncidentEntity
from Domain.Entities.Deprecated.IncidentAssessmentEntity import IncidentAssessmentEntity


class IIncidentReasoningCommand(ABC):
    @abstractmethod
    async def analyze_async(
        self, incident: IncidentEntity, conversation_history: list[dict[str, str]], instructions: str, cancellation_event: asyncio.Event | None = None
    ) -> IncidentAssessmentEntity:
        pass

    @abstractmethod
    async def generate_response_async(self, incident: IncidentEntity, evidence: list[EvidenceEntity], instructions: str, cancellation_event: asyncio.Event | None = None) -> str:
        pass
