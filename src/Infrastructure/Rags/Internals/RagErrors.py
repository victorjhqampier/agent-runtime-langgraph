class RagInfrastructureError(Exception):
    """Error normalizado de infraestructura RAG."""


class RagResourceNotFoundError(RagInfrastructureError):
    """El recurso RAG configurado no existe o no es accesible."""


class RagProviderUnavailableError(RagInfrastructureError):
    """El proveedor RAG no está disponible temporalmente."""


class RagQueryError(RagInfrastructureError):
    """La consulta o sus filtros no son válidos para el proveedor."""


class RagRetrievalTimeoutError(RagProviderUnavailableError):
    """La recuperación excedió el tiempo permitido."""
