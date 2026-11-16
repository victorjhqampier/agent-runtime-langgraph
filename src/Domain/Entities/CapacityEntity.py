from dataclasses import dataclass

@dataclass(frozen=True)

class CapacityEntity:
    """
    Capacidad funcional disponible para un perfil.
    Define qué comportamiento puede realizar el agente.
    """
    code: str
    name: str
    description: str
    enabled: bool = True