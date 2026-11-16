from typing import Any
from pydantic import BaseModel, Field, ConfigDict
from langchain_core.messages import BaseMessage
from langchain_core.runnables import RunnableConfig


class ChatLlmReqAdapter(BaseModel):
    """
    Solicitud universal para ejecutar inferencias conversacionales.
    Utiliza mensajes y configuración estándar de LangChain/LangGraph, sin depender de un proveedor específico.
    """

    model_config = ConfigDict(arbitrary_types_allowed=True)
    messages: list[BaseMessage] = Field(default_factory=list)
    config: RunnableConfig | None = None
    temperature: float | None = Field(default=0.5, ge=0.0, le=2.0)
    max_tokens: int | None = Field(default=50, gt=0)
    tools: list[dict[str, Any]] = Field(default_factory=list)