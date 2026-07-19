from fastapi import FastAPI
from app.api.audit import router as audit_router
from app.schemas import HealthResponse
from app.services.controls_loader import load_controls

app = FastAPI(
    title="ISO 27002 Auditor API",
    version="0.5.0",
    description="Local backend for policy audit MVP"
)

app.include_router(audit_router)


@app.get("/health", response_model=HealthResponse)
def health_check():
    controls = load_controls()
    return HealthResponse(
        status="ok",
        controls_loaded=len(controls)
    )