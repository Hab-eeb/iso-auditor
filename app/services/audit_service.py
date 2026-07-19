import json
from typing import List

from pydantic import BaseModel

from app.schemas import Control, ControlAssessment, AuditSummary
from app.services.llm_service import call_llm_json_with_fallback


class ControlAssessmentBatch(BaseModel):
    assessments: List[ControlAssessment]


def _build_controls_payload(controls: List[Control]) -> List[dict]:
    return [
        {
            "id": c.id,
            "title": c.title,
            "theme": c.theme,
            "summary": c.summary,
            "checklist": c.checklist,
        }
        for c in controls
    ]


def assess_controls_against_policy(policy_text: str, controls: List[Control]) -> List[ControlAssessment]:
    if not controls:
        return []

    controls_payload = _build_controls_payload(controls)

    system_prompt = """
You are a senior ISO/IEC 27002:2022 auditor performing a document coverage review.

Your task is to assess whether each provided control is addressed in the policy text.

Rules:
- Use only the provided policy text and provided controls.
- Do not invent controls or evidence.
- For each control, assign one status:
  - covered: the policy clearly addresses the control
  - partial: the policy addresses it incompletely or indirectly
  - missing: the policy does not meaningfully address it
- confidence must be an integer from 0 to 100.
- evidence_excerpt must be a short quote or excerpt from the policy text. If no evidence exists, return an empty string.
- rationale must explain the decision briefly.
- remediation_clause must provide a short draft clause only when status is partial or missing.
- If status is covered, remediation_clause can be an empty string.
- Return JSON only.
""".strip()

    user_prompt = f"""
Controls to assess:
{json.dumps(controls_payload, ensure_ascii=False)}

Policy text:
\"\"\"{policy_text}\"\"\"

Return JSON in this format:
{{
  "assessments": [
    {{
      "control_id": "5.1",
      "title": "Policies for information security",
      "status": "covered",
      "confidence": 91,
      "evidence_excerpt": "The organization shall maintain an information security policy approved by management.",
      "rationale": "The policy explicitly defines and requires approval of an information security policy.",
      "remediation_clause": ""
    }}
  ]
}}
""".strip()

    parsed = call_llm_json_with_fallback(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        response_model=ControlAssessmentBatch,
    )

    batch = ControlAssessmentBatch(**parsed)
    return batch.assessments


def build_audit_summary(assessments: List[ControlAssessment]) -> AuditSummary:
    total = len(assessments)
    covered = sum(1 for a in assessments if a.status == "covered")
    partial = sum(1 for a in assessments if a.status == "partial")
    missing = sum(1 for a in assessments if a.status == "missing")

    if total == 0:
        score = 0.0
    else:
        score = round(((covered * 1.0) + (partial * 0.5)) / total * 100, 2)

    return AuditSummary(
        total_controls=total,
        covered=covered,
        partial=partial,
        missing=missing,
        compliance_score=score,
    )