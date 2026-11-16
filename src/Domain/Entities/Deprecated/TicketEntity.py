from pydantic import BaseModel, ConfigDict, Field, model_validator


class TicketEntity(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    ticket_id: str = Field(..., description="External identifier of the service desk ticket.")
    status: str = Field(..., description="Current status reported by the ticketing system.")

    @model_validator(mode="after")
    def validate_required_text(self) -> "TicketEntity":
        if not self.ticket_id.strip():
            raise ValueError("Ticket id cannot be empty")
        if not self.status.strip():
            raise ValueError("Ticket status cannot be empty")
        return self
