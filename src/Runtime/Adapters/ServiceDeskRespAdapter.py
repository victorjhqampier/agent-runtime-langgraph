from pydantic import BaseModel, Field

class ServiceDeskRespAdapter(BaseModel):
    """
    Respuesta universal del service desk.
    Contiene el estado, número de ticket y mensaje adicional proporcionados por el service desk.
    """

    status:bool = Field(..., description="Estado de la respuesta del service desk.")
    ticket_number: str | None = Field(default=None, description="Número de ticket asignado por el service desk.")
    message: str | None = Field(default=None, description="Mensaje adicional del service desk.")
    