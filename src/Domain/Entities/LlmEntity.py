from pydantic import BaseModel, ConfigDict, Field


class LlmEntity(BaseModel):
    """Configuración externa de un modelo de lenguaje disponible para Runtime."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    key: str = Field(..., min_length=1, description="Clave lógica de la configuración del modelo (ejemplo: RESEARCHER_MODEL).")
    provider_key: str = Field(..., min_length=1, description="Clave del proveedor o estrategia que ejecutará el modelo (ejemplo: BEDROCK).")
    model_id: str = Field(..., min_length=1, description="Identificador físico del modelo dentro del proveedor (ejemplo: amazon.nova-pro-v1:0).")
    enabled: bool = Field(default=True, description="Indica si la configuración del modelo está habilitada para su uso (ejemplo: true).")
