from pydantic import BaseModel, Field

class TicketEntity(BaseModel):
    ticket_id: str = Field(..., description="External identifier of the service desk ticket.")
    description: str = Field(..., description="Description of the service desk ticket.")
    created_at: str = Field(..., description="Creation timestamp of the service desk ticket.")

