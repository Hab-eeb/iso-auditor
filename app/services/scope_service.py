import json
from typing import List, Optional

from app.schemas import Control, PredictedScope, Theme
from app.services.llm_service import call_llm_json_with_fallback


def _build_controls_scope_reference(controls: List[Control]) -> List[dict]:
    return [
        {
            "id": c.id,
            "title": c.title,
            "clause": c.clause,
            "theme": c.theme,
            "summary": c.summary
        }
        for c in controls
    ]


def infer_scope_from_policy(policy_text: str, controls: List[Control]) -> PredictedScope:
    control_reference = _build_controls_scope_reference(controls)

    system_prompt = """
You are a senior ISO/IEC 27002:2022 auditor.

Your task is to infer which themes, clauses, and controls are most relevant to a policy document.

Rules:
- Use only the controls provided.
- Do not invent control IDs.
- Predict the most relevant themes and clauses from the policy text.
- Keep the rationale short and practical.
- Return JSON only.
""".strip()

    user_prompt = f"""
Available ISO 27002 controls:
{json.dumps(control_reference, ensure_ascii=False)}

Policy text:
\"\"\"{policy_text[:12000]}\"\"\"

Return JSON in this format:
{{
  "predicted_themes": ["physical"],
  "predicted_clauses": [7],
  "predicted_control_ids": ["7.1", "7.2", "7.3"],
  "rationale": "This document mainly discusses physical access, secure areas, and equipment protection."
}}
""".strip()

    parsed = call_llm_json_with_fallback(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        response_model=PredictedScope,
    )

    return PredictedScope(**parsed)


def select_controls_by_themes(controls: List[Control], selected_themes: Optional[List[str]]) -> List[Control]:
    if not selected_themes:
        return controls

    selected_set = set(selected_themes)
    return [c for c in controls if c.theme in selected_set]

def select_controls_by_inferred_scope(controls: List[Control], scope: PredictedScope) -> List[Control]:
    predicted_ids = set(scope.predicted_control_ids)
    selected = [c for c in controls if c.id in predicted_ids]

    if selected:
        return selected

    predicted_themes = set(scope.predicted_themes)
    if predicted_themes:
        return [c for c in controls if c.theme in predicted_themes]

    predicted_clauses = set(scope.predicted_clauses)
    if predicted_clauses:
        return [c for c in controls if c.clause in predicted_clauses]

    return controls