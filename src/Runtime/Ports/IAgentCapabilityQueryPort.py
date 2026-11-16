from abc import ABC, abstractmethod
from Domain.Entities.CapacityEntity import CapacityEntity
from Domain.Entities.ToolEntity import ToolEntity


class IAgentCapabilityQueryPort(ABC):
    """
    Contrato de consulta de capacidades y herramientas del agente.
    """

    @abstractmethod
    async def get_capabilities_async(self, user_profile_id: str) -> list[CapacityEntity]:
        """
        Recupera las capacidades disponibles para un perfil.

        Args:
            user_profile_id: Identificador del perfil de usuario.

        Returns:
            list[CapacityEntity]: Capacidades habilitadas para el perfil.
        """
        ...

    @abstractmethod
    async def get_tools_async(self, user_profile_id: str, capability: str) -> list[ToolEntity]:
        """
        Recupera las herramientas autorizadas para una capacidad.

        La consulta debe considerar tanto el perfil del usuario
        como la capacidad solicitada.

        Args:
            user_profile_id: Identificador del perfil de usuario.
            capability: Código de la capacidad que se desea consultar.

        Returns:
            list[ToolEntity]: Herramientas habilitadas para esa capacidad
            y autorizadas para el perfil.
        """
        ...