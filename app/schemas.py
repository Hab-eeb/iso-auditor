from typing import List, Literal, Optional
from pydantic import BaseModel

Theme = Literal["organizational", "people", "physical", "technological"]
CoverageStatus = Literal["covered", "partial", "missing"]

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

class PredictedScope(BaseModel):
    predicted_themes: List[Theme]
    predicted_clauses: List[int]
    predicted_control_ids: List[str]
    rationale: str

class ControlAssessment(BaseModel):
    control_id: str
    title: str
    status: CoverageStatus
    confidence: int
    evidence_excerpt: str
    rationale: str
    remediation_clause: str

class AuditSummary(BaseModel):
    total_controls: int
    covered: int
    partial: int
    missing: int
    compliance_score: float

class HealthResponse(BaseModel):
    status: str
    controls_loaded: int

class AuditResponse(BaseModel):
    filename: str
    content_type: str
    size_bytes: int
    page_count: int
    extracted_characters: int
    preview: str
    selected_themes: Optional[List[Theme]] = None
    scope: PredictedScope
    selected_controls_count: int
    selected_controls: List[Control]
    assessments: List[ControlAssessment]
    summary: AuditSummary
    message: str