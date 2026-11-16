from typing import TypedDict, NotRequired
from langchain_core.messages import AIMessage


class NoulResponseAdapter(TypedDict):
    """Resultado de una evaluación binaria."""
    value: bool
    probability: NotRequired[float]
    message: NotRequired[AIMessage]


class ChoiceResponseAdapter(TypedDict):
    """Resultado de una selección entre alternativas."""
    selected: str
    probabilities: NotRequired[dict[str, float]]
    message: NotRequired[AIMessage]


class ScoreResponseAdapter(TypedDict):
    """Resultado de una evaluación numérica."""
    score: float
    message: NotRequired[AIMessage]