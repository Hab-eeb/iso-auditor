from typing import Optional, List
from fastapi import APIRouter, File, UploadFile, HTTPException, Form

from app.schemas import AuditResponse, PredictedScope
from app.services.pdf_service import extract_text_from_pdf, build_text_preview
from app.services.controls_loader import load_controls
from app.services.scope_service import (
    infer_scope_from_policy,
    select_controls_by_themes,
    select_controls_by_inferred_scope,
)
from app.services.audit_service import assess_controls_against_policy, build_audit_summary

router = APIRouter(prefix="/audit", tags=["audit"])

VALID_THEMES = {"organizational", "people", "physical", "technological"}


def normalize_selected_themes(selected_themes: Optional[List[str]]) -> Optional[List[str]]:
    if not selected_themes:
        return None

    cleaned = []
    for theme in selected_themes:
        if theme is None:
            continue
        t = theme.strip().lower()
        if not t:
            continue
        if t not in VALID_THEMES:
            raise HTTPException(status_code=400, detail=f"Invalid theme: {theme}")
        cleaned.append(t)

    cleaned = list(dict.fromkeys(cleaned))
    return cleaned or None


@router.post("", response_model=AuditResponse)
async def audit_file(
    file: UploadFile = File(...),
    selected_themes: Optional[List[str]] = Form(default=None),
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")

    allowed_types = {
        "application/pdf",
        "application/octet-stream"
    }

    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported content type: {file.content_type}. Only PDF is supported."
        )

    file_bytes = await file.read()
    size_bytes = len(file_bytes)

    if size_bytes == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")

    try:
        extracted_text, page_count = extract_text_from_pdf(file_bytes)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF extraction failed: {str(e)}")

    if not extracted_text.strip():
        raise HTTPException(
            status_code=400,
            detail="No readable text could be extracted from this PDF."
        )

    controls = load_controls()
    normalized_themes = normalize_selected_themes(selected_themes)

    try:
        if normalized_themes:
            selected_controls = select_controls_by_themes(controls, normalized_themes)
            scope = PredictedScope(
                predicted_themes=normalized_themes,
                predicted_clauses=sorted(list({c.clause for c in selected_controls})),
                predicted_control_ids=[c.id for c in selected_controls],
                rationale="Themes provided by user input."
            )
        else:
            inferred_scope = infer_scope_from_policy(extracted_text, controls)
            selected_controls = select_controls_by_inferred_scope(controls, inferred_scope)
            scope = inferred_scope
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Scope inference failed: {str(e)}")

    try:
        assessments = assess_controls_against_policy(extracted_text, selected_controls)
        summary = build_audit_summary(assessments)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Control assessment failed: {str(e)}")

    preview = build_text_preview(extracted_text)

    return AuditResponse(
        filename=file.filename,
        content_type=file.content_type or "unknown",
        size_bytes=size_bytes,
        page_count=page_count,
        extracted_characters=len(extracted_text),
        preview=preview,
        selected_themes=normalized_themes,
        scope=scope,
        selected_controls_count=len(selected_controls),
        selected_controls=selected_controls,
        assessments=assessments,
        summary=summary,
        message="PDF uploaded, scope determined, and control assessments completed successfully."
    )