from typing import Any
from pydantic import BaseModel, ConfigDict, Field, field_validator

class RagReqAdapter(BaseModel):
    """
    Solicitud de recuperación de información.

    Consulta un motor RAG existente sin administrar
    sus procesos de ingesta, indexación o generación de embeddings.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")
    query: str = Field(..., min_length=1, description="Texto de consulta.")
    top_k: int = Field(default=5, ge=1, le=100)
    filters: dict[str, Any] | None = Field(default=None)

    @field_validator("query")
    @classmethod
    def validate_query(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("RAG query cannot be empty")
        return value
