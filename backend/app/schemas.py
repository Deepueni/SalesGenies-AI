from pydantic import BaseModel, Field, ConfigDict
from typing import Optional

class LeadCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: str = ""
    company: str = ""
    role: str = ""
    deal_value: float = Field(default=0, ge=0)
    status: str = "NEW"
    notes: str = ""

class LeadUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    company: Optional[str] = None
    role: Optional[str] = None
    deal_value: Optional[float] = Field(default=None, ge=0)
    status: Optional[str] = None
    notes: Optional[str] = None

class LeadOut(LeadCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)
