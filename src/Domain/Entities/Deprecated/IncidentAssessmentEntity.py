from Domain.Enums.IncidentPriorityEnum import IncidentPriorityEnum
from pydantic import BaseModel, ConfigDict, Field, model_validator


class IncidentAssessmentEntity(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    in_scope: bool = Field(..., description="Whether the request belongs to the supported service desk scope.")
    requires_clarification: bool = Field(..., description="Whether additional user information is required.")
    clarification_question: str | None = Field(default=None, description="Question to ask when the assessment is incomplete.")
    category: str | None = Field(default=None, description="Normalized incident category, when identified.")
    search_query: str | None = Field(default=None, description="Query used to find authorized evidence.")
    priority: IncidentPriorityEnum = Field(default=IncidentPriorityEnum.NORMAL, description="Priority assigned to the incident.")

    @model_validator(mode="after")
    def validate_consistency(self) -> "IncidentAssessmentEntity":
        if self.requires_clarification and (self.clarification_question is None or not self.clarification_question.strip()):
            raise ValueError("An assessment requiring clarification must provide a question")
        if self.in_scope and not self.requires_clarification and (self.search_query is None or not self.search_query.strip()):
            raise ValueError("An assessable incident must provide an evidence search query")
        return self
