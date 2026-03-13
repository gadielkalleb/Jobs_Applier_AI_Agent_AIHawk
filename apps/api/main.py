import sys
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

sys.path.append(str(Path(__file__).resolve().parent.parent.parent))

from apps.api.routes.v1.resume import router as resume_router
from apps.api.routes.v1.automation import router as automation_router
from apps.api.core.auth import get_current_user
from fastapi import Depends

app = FastAPI(
    title="Vaga Automática API Clone",
    description="API for generating highly tailored CVs and Cover Letters via AIHawk.",
    version="1.0.0"
)

# CORS configuration for the Dashboard and Chrome Extension
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # TODO: Restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Protect all v1 routes with Supabase Auth
app.include_router(
    resume_router, 
    prefix="/v1",
    dependencies=[Depends(get_current_user)]
)
app.include_router(
    automation_router, 
    prefix="/v1/automation",
    dependencies=[Depends(get_current_user)]
)

@app.get("/health")
def health_check():
    return {"status": "ok", "message": "Vaga Automática API is running smoothly."}

