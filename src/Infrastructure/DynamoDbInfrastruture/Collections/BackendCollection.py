from typing import Any, Literal
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field

class BackendCollection(BaseModel):
    model_config = ConfigDict(extra="forbid", validate_assignment=True, strict=True)

    Identity: str # PK
    Data: dict[str, Any] #dato que se requiere guardar
    Types: Literal["chat", "message", "model"] # chat, message, model
    UserId: str = "None"
    ModelId: str = "None"
    Views: int = 0
    UpdatedAt: str | None = None
    ExpireIn: int | None = Field(default=None, ge=0)

    def to_dict(self)->dict:
        return {
            "_identity": self.Identity,
            "data": self.Data,
            "type": self.Types,
            "userId": self.UserId,
            "modelId": self.ModelId,
            "views": self.Views,
            "updatedAt": self.UpdatedAt,
            "expireIn": self.ExpireIn
        }
    
    @classmethod
    def from_dict(cls, data:dict | None) -> "BackendCollection | None":
        if not data:
            return None
        
        # Convert Decimal values from DynamoDB to int
        views = data.get("views", 0)
        if isinstance(views, Decimal):
            views = int(views)
        
        expire_in = data.get("expireIn", None)
        if expire_in is not None and isinstance(expire_in, Decimal):
            expire_in = int(expire_in)
            
        return cls(
            Identity = data.get("_identity", ""),
            Data = data.get("data", {}),
            Types = data.get("type", ""),
            UserId = data.get("userId", "None"),
            ModelId = data.get("modelId", "None"),
            Views = views,
            UpdatedAt = data.get("updatedAt", None),
            ExpireIn = expire_in
        )
