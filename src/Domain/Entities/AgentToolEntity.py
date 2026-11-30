from typing import Annotated, Literal, Union

from pydantic import BaseModel, ConfigDict, Field, model_validator

from Domain.Enums.ToolEnums import (
    ToolAgentCode,
    ToolFunctionalType,
    ToolIntegrationType,
    ToolLifecycleStatus,
    ToolOperationType,
    ToolParameterType,
    ToolRiskLevel,
)


class _ToolIntegrationConfig(BaseModel):
    """Base interna para configuraciones tipadas de integración."""

    model_config = ConfigDict(frozen=True, extra="forbid")


class RagToolConfig(_ToolIntegrationConfig):
    """Configuración para integraciones RAG."""

    integration_type: Literal[ToolIntegrationType.RAG] = ToolIntegrationType.RAG
    configuration_key: str = Field(..., min_length=1, description="Clave de la configuración RagEntity.")


class ApiToolConfig(_ToolIntegrationConfig):
    """Configuración para integraciones API REST."""

    integration_type: Literal[ToolIntegrationType.API] = ToolIntegrationType.API
    operation_key: str = Field(..., min_length=1, description="Clave lógica de la operación API.")


class McpToolConfig(_ToolIntegrationConfig):
    """Configuración para integraciones MCP."""

    integration_type: Literal[ToolIntegrationType.MCP] = ToolIntegrationType.MCP
    server_key: str = Field(..., min_length=1, description="Clave lógica del servidor MCP autorizado.")
    remote_tool_name: str = Field(..., min_length=1, description="Nombre del tool publicado por el servidor MCP.")


class JdbcToolConfig(_ToolIntegrationConfig):
    """Configuración para integraciones JDBC."""

    integration_type: Literal[ToolIntegrationType.JDBC] = ToolIntegrationType.JDBC
    query_key: str = Field(..., min_length=1, description="Clave de una consulta parametrizada autorizada.")


class SdkToolConfig(_ToolIntegrationConfig):
    """Configuración para integraciones SDK."""

    integration_type: Literal[ToolIntegrationType.SDK] = ToolIntegrationType.SDK
    operation_key: str = Field(..., min_length=1, description="Clave lógica de la operación SDK.")


class LocalToolConfig(_ToolIntegrationConfig):
    """Configuración para integraciones locales."""

    integration_type: Literal[ToolIntegrationType.LOCAL] = ToolIntegrationType.LOCAL
    operation_key: str = Field(..., min_length=1, description="Clave lógica de la operación local.")


ToolIntegrationConfig = Annotated[
    Union[
        RagToolConfig,
        ApiToolConfig,
        McpToolConfig,
        JdbcToolConfig,
        SdkToolConfig,
        LocalToolConfig,
    ],
    Field(discriminator="integration_type"),
]


class ToolParameterSchema(BaseModel):
    """Definición tipada de un parámetro de entrada."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    type: ToolParameterType = Field(..., description="Tipo JSON del parámetro.")
    description: str | None = Field(default=None, description="Descripción del parámetro.")
    enum: tuple[str, ...] | None = Field(default=None, description="Valores permitidos del parámetro.")


class ToolInputSchema(BaseModel):
    """Subconjunto validado de JSON Schema para argumentos de tools."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    type: Literal["object"] = "object"
    properties: dict[str, ToolParameterSchema] = Field(default_factory=dict, description="Parámetros disponibles.")
    required: tuple[str, ...] = Field(default_factory=tuple, description="Parámetros obligatorios.")
    additional_properties: bool = Field(default=False, description="Permite parámetros no declarados.")

    @model_validator(mode="after")
    def validate_required_properties(self) -> "ToolInputSchema":
        missing = set(self.required) - set(self.properties)
        if missing:
            raise ValueError(f"Required parameters must exist in properties: {sorted(missing)}")
        return self


class AgentToolEntity(BaseModel):
    """Tool gobernado del inventario central de capacidades del agente."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    code: str = Field(..., min_length=1, description="Código estable del tool.")
    name: str = Field(..., min_length=1, description="Nombre legible del tool.")
    description: str = Field(..., min_length=1, description="Descripción de la capacidad ejecutable.")
    capability: str = Field(..., min_length=1, description="Código de la capability que habilita este tool.")
    functional_type: ToolFunctionalType = Field(..., description="Clasificación funcional del tool.")
    integration_type: ToolIntegrationType = Field(..., description="Única integración utilizada por el tool.")
    integration_config: ToolIntegrationConfig = Field(..., description="Configuración tipada de la integración.")
    implementation_key: str = Field(..., min_length=1, description="Clave estable del adapter o port.")
    input_schema: ToolInputSchema = Field(
        default_factory=ToolInputSchema,
        description="Schema de argumentos aceptados.",
    )
    operation: ToolOperationType = Field(..., description="Indica si lee o modifica información.")
    risk_level: ToolRiskLevel = Field(..., description="Nivel de riesgo operacional.")
    allowed_agents: list[ToolAgentCode] = Field(default_factory=list, description="Agentes autorizados.")
    required_roles_or_scopes: list[str] = Field(default_factory=list, description="Roles o scopes requeridos.")
    timeout_seconds: float = Field(default=9.0, gt=0, le=120, description="Timeout máximo de ejecución.")
    requires_approval: bool = Field(default=False, description="Requiere aprobación humana.")
    requires_idempotency: bool = Field(default=False, description="Requiere una clave idempotente.")
    lifecycle_status: ToolLifecycleStatus = Field(
        default=ToolLifecycleStatus.PLANNED,
        description="Estado del ciclo de vida.",
    )
    enabled: bool = Field(default=True, description="Indica si puede utilizarse.")
    version: int = Field(default=1, ge=1, description="Versión del contrato.")

    @model_validator(mode="after")
    def validate_inventory_rules(self) -> "AgentToolEntity":
        if self.integration_config.integration_type != self.integration_type:
            raise ValueError("integration_type must match integration_config.integration_type")
        if self.enabled and self.lifecycle_status != ToolLifecycleStatus.AVAILABLE:
            raise ValueError("An enabled tool must have AVAILABLE lifecycle_status")
        if self.operation == ToolOperationType.WRITE and not self.requires_idempotency:
            raise ValueError("Write tools must require idempotency")
        return self
