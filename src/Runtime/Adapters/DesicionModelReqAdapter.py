from typing import TypedDict
from langchain_core.messages import BaseMessage


class NoulRequestAdapter(TypedDict):
    """Evalúa una condición binaria."""
    messages: list[BaseMessage]
    condition: str


class ChoiceRequestAdapter(TypedDict):
    """Selecciona una alternativa entre opciones disponibles."""
    messages: list[BaseMessage]
    question: str
    options: list[str]


class ScoreRequestAdapter(TypedDict):
    """Evalúa una situación mediante una escala numérica."""
    messages: list[BaseMessage]
    question: str
    min_score: int
    max_score: int