from fastapi import APIRouter, File, UploadFile, HTTPException
from app.schemas import AuditInitResponse
from app.services.pdf_service import extract_text_from_pdf, build_text_preview

router = APIRouter(prefix="/audit", tags=["audit"])


@router.post("", response_model=AuditInitResponse)
async def audit_file(file: UploadFile = File(...)):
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

    preview = build_text_preview(extracted_text)

    return AuditInitResponse(
        filename=file.filename,
        content_type=file.content_type or "unknown",
        size_bytes=size_bytes,
        page_count=page_count,
        extracted_characters=len(extracted_text),
        preview=preview,
        message="PDF uploaded and text extracted successfully."
    )