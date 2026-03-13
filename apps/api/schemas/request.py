from pydantic import BaseModel, Field
from typing import Optional, Dict, Any

class ResumeGenerationRequest(BaseModel):
    resume_data: Dict[str, Any]
    style_name: str = "style_1"
    openai_api_key: Optional[str] = None # Optional now, can use fallback from .env
    job_description: Optional[str] = None  # Using JD text direct to avoid scraping initially

class ParseLinkedInProfileRequest(BaseModel):
    raw_profile_data: Dict[str, Any] = Field(..., description="Raw JSON or DOM structure scraped from the user's LinkedIn profile by the Chrome Extension")
    openai_api_key: Optional[str] = None
