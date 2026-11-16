from Domain.Enums.IncidentPriorityEnum import IncidentPriorityEnum
from Domain.Enums.IncidentStatusEnum import IncidentStatusEnum
from Domain.ValueObjects.IncidentIdValueObject import IncidentIdValueObject
from Domain.ValueObjects.TenantIdValueObject import TenantIdValueObject
from pydantic import BaseModel, ConfigDict, Field, model_validator


class IncidentEntity(BaseModel):
    model_config = ConfigDict(validate_assignment=True, extra="forbid")

    id: IncidentIdValueObject = Field(..., description="Unique identifier of the incident.")
    tenant_id: TenantIdValueObject = Field(..., description="Tenant that owns the incident.")
    session_id: str = Field(..., description="Session identifier associated with the incident.")
    conversation_id: str = Field(..., description="Conversation identifier associated with the incident.")
    description: str = Field(..., description="User-provided description of the incident.")
    status: IncidentStatusEnum = Field(default=IncidentStatusEnum.OPEN, description="Current lifecycle status of the incident.")
    priority: IncidentPriorityEnum = Field(default=IncidentPriorityEnum.NORMAL, description="Operational priority of the incident.")
    category: str | None = Field(default=None, description="Normalized incident category, when identified.")

    @model_validator(mode="after")
    def validate_required_text(self) -> "IncidentEntity":
        if not self.session_id.strip():
            raise ValueError("Incident session id cannot be empty")
        if not self.conversation_id.strip():
            raise ValueError("Incident conversation id cannot be empty")
        if not self.description.strip():
            raise ValueError("Incident description cannot be empty")
        return self

    def escalate(self) -> None:
        if self.status in {IncidentStatusEnum.RESOLVED, IncidentStatusEnum.CLOSED}:
            raise ValueError("Resolved or closed incidents cannot be escalated")
        self.status = IncidentStatusEnum.ESCALATED
