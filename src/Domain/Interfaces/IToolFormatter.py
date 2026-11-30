from abc import ABC, abstractmethod
from collections.abc import Sequence

from Domain.Entities.AgentToolEntity import AgentToolEntity


class IToolFormatter(ABC):
    """Contrato para proyectar tools autorizadas al formato del LLM."""

    @abstractmethod
    def format_for_llm(self, tools: Sequence[AgentToolEntity]) -> list[dict[str, object]]:
        """Devuelve definiciones serializables sin ejecutar ninguna integración."""
        ...
