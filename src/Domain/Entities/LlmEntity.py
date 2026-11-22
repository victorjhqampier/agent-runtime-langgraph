from pydantic import BaseModel, Field

class LlmEntity(BaseModel):
    provider: str = Field(..., description="External identifier of the LLM provider.")
    model: str = Field(..., description="Model name of the LLM.")

