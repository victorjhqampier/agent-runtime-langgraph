from pydantic import BaseModel, ConfigDict, Field, model_validator


class EvidenceEntity(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    document_id: str = Field(..., description="Stable identifier of the evidence document.")
    content: str = Field(..., description="Evidence content retrieved from an authorized source.")
    version: str | None = Field(default=None, description="Version of the source document, when available.")
    section: str | None = Field(default=None, description="Document section containing the evidence, when available.")
    authorized: bool = Field(default=False, description="Whether the evidence is authorized for this request.")
    current: bool = Field(default=False, description="Whether the evidence belongs to the current source version.")

    @model_validator(mode="after")
    def validate_required_text(self) -> "EvidenceEntity":
        if not self.document_id.strip():
            raise ValueError("Evidence document id cannot be empty")
        if not self.content.strip():
            raise ValueError("Evidence content cannot be empty")
        return self

    @property
    def is_usable(self) -> bool:
        return self.authorized and self.current
