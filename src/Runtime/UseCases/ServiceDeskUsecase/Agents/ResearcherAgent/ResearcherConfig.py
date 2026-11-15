from pydantic import BaseModel

class ResearcherConfig(BaseModel):
    maximum_clarification_attempts: int = 2