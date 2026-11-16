from abc import ABC, abstractmethod
from Runtime.Adapters.DesicionModelReqAdapter import NoulRequestAdapter, ChoiceRequestAdapter, ScoreRequestAdapter
from Runtime.Adapters.DesicionModelRespAdapter import NoulResponseAdapter, ChoiceResponseAdapter, ScoreResponseAdapter

class IDecisionalModelPort(ABC):

    @abstractmethod
    async def invoke_noul_async(self, session_id: str, model: str, request: NoulRequestAdapter) -> NoulResponseAdapter:
        """
        La conversión a True/False corresponde a una política de decisión que establezca un umbral explícito.
        """
        pass

    @abstractmethod
    async def invoke_choice_async(self, session_id: str, model: str, request: ChoiceRequestAdapter) -> ChoiceResponseAdapter:
        """
        Puede incluir las probabilidades de cada alternativa, según las capacidades del proveedor.
        """
        pass

    @abstractmethod
    async def invoke_score_async(self, session_id: str, model: str, request: ScoreRequestAdapter) -> ScoreResponseAdapter:
        """
        Devuelve el resultado de la evaluación y los valores asociados que proporcione el modelo.
        """
        ...