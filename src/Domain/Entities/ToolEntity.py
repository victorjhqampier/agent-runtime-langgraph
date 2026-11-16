from dataclasses import dataclass, field
from typing import Any

@dataclass(frozen=True)
class ToolEntity:
    """
    Herramienta asociada a una capacidad.

    Describe una operación que el agente puede solicitar,
    sin incluir su implementación tecnológica.
    """
    code: str
    name: str
    description: str
    parameters: dict[str, Any] = field(default_factory=dict)
    enabled: bool = True