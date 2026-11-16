from pydantic import BaseModel, Field


class UserEntity(BaseModel):
    user_id: str = Field(..., description="Stable identifier of the user.")
    profile_id: str = Field(..., description="Identifier of the user's profile.")
    first_name: str = Field(..., description="First name of the user.")
    last_name: str = Field(..., description="Last name of the user.")
    email: str = Field(..., description="Email address of the user.")