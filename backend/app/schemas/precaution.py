"""OceanWatch — Precaution Schemas"""

from typing import Optional

from pydantic import BaseModel


class PrecautionResponse(BaseModel):
    class Config:
        from_attributes = True

    id: str
    hazard_type: str
    title: str
    description: str
    safety_guidelines: Optional[str] = None
    evacuation_advice: Optional[str] = None
    dos: Optional[str] = None
    donts: Optional[str] = None
    emergency_contacts: Optional[str] = None
    icon: Optional[str] = None
