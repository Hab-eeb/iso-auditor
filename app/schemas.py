from typing import List, Literal, Optional
from pydantic import BaseModel

Theme = Literal["organizational", "people", "physical", "technological"]

class ControlAttributes(BaseModel):
    cia: List[str] = []
    control_type: List[str] = []
    default_applicability: Optional[str] = None

class Control(BaseModel):
    id: str
    title: str
    clause: int
    theme: Theme
    iso_reference: str
    summary: str
    checklist: List[str]
    notes: Optional[str] = None
    attributes: Optional[ControlAttributes] = None

class HealthResponse(BaseModel):
    status: str
    controls_loaded: int

class AuditInitResponse(BaseModel):
    filename: str
    content_type: str
    size_bytes: int
    page_count: int
    extracted_characters: int
    preview: str
    message: str