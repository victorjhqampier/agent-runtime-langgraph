from pydantic import BaseModel, ConfigDict, Field


class RagEntity(BaseModel):
    """Configuración dinámica de enrutamiento RAG cargada desde la fuente de configuración."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    key: str = Field(..., min_length=1, description="Clave funcional de la configuración RAG (ejemplo: CREDIT_REGULATIONS).")
    provider_key: str = Field(..., min_length=1, description="Clave de la estrategia del proveedor registrada en Infrastructure (ejemplo: BEDROCK_KB).")
    resource_key: str = Field(..., min_length=1, description="Identificador del recurso del proveedor, como un ID de Knowledge Base o nombre de colección (ejemplo: kb-credit-prod).")
    tenant_id: str = Field(..., min_length=1, description="Tenant propietario o autorizado para utilizar la configuración RAG (ejemplo: tenant-001).")
    enabled: bool = Field(default=True, description="Indica si la configuración RAG puede utilizarse (ejemplo: true).")
