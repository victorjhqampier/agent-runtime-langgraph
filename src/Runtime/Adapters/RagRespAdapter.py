from typing import Any
from pydantic import BaseModel, ConfigDict, Field
from langchain_core.documents import Document

class RagRespAdapter(BaseModel):
    """
    Resultado normalizado de recuperación de contexto.

    Utiliza Document, el objeto estándar de LangChain,
    para representar documentos o fragmentos recuperados.
    """

    model_config = ConfigDict(frozen=True, extra="forbid", arbitrary_types_allowed=True)
    documents: list[Document] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)
