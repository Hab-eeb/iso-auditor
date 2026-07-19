from fastapi import APIRouter, File, UploadFile, HTTPException
from app.schemas import AuditInitResponse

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

    content = await file.read()
    size_bytes = len(content)

    if size_bytes == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")

    return AuditInitResponse(
        filename=file.filename,
        content_type=file.content_type or "unknown",
        size_bytes=size_bytes,
        message="Upload received successfully. Phase 2 backend is working."
    )