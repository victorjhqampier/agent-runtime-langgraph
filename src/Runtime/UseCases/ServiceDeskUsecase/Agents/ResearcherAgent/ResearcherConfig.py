from pydantic import BaseModel


class ResearcherConfig(BaseModel):
    maximum_tool_calls: int = 4
    maximum_sources: int = 20
    timeout_seconds: float = 9.0
