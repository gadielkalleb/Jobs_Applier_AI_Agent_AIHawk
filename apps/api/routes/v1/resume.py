from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.responses import Response
from pathlib import Path
import base64
import traceback

from apps.api.schemas.request import ResumeGenerationRequest, ParseLinkedInProfileRequest
from apps.api.services.aihawk.resume_schemas.resume import Resume
from apps.api.services.aihawk.libs.resume_and_cover_builder import ResumeFacade, ResumeGenerator, StyleManager
from apps.api.services.aihawk.utils.chrome_utils import init_browser

import fitz  # PyMuPDF
from apps.api.services.aihawk.libs.profile_parser import ProfileParser

router = APIRouter()
@router.post("/parse-resume-pdf")
async def parse_resume_pdf(file: UploadFile = File(...)):
    """
    Receives a PDF resume, parses its text, and returns a JSON payload matching 
    the Resume generation schema.
    Used for onboarding users who upload their existing CVs.
    """
    try:
        # Read the file contents
        content = await file.read()
        
        # Extract text from the PDF using PyMuPDF
        pdf_document = fitz.open(stream=content, filetype="pdf")
        text = ""
        for page_num in range(pdf_document.page_count):
            page = pdf_document.load_page(page_num)
            text += page.get_text()
            
        # Parse it with LLM
        parser = ProfileParser()
        parsed_resume = parser.parse_from_text(text)
        
        # Return the pydantic model as dictionary
        return parsed_resume.model_dump()
        
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/parse-linkedin-profile")
async def parse_linkedin_profile(request: ParseLinkedInProfileRequest):
    """
    Receives raw JSON/DOM from the Chrome Extension scraping the user's LinkedIn profile,
    and maps it to our internal JSON schema using LLM.
    """
    try:
        # We process the raw dictionary as string context for the LLM
        import json
        raw_text = json.dumps(request.raw_profile_data, indent=2)
        
        parser = ProfileParser(api_key=request.openai_api_key)
        parsed_resume = parser.parse_from_text(raw_text)
        
        return parsed_resume.model_dump()
        
    except BaseException as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/generate-resume")
def generate_resume(request: ResumeGenerationRequest):
    try:
        from pathlib import Path as BasePath
        from apps.api.services.aihawk.libs.resume_and_cover_builder.config import global_config
        from apps.api.core.config import settings

        # Set up module paths for the resume/cover letter engine
        base_dir = BasePath(__file__).parent.parent.parent / "services" / "aihawk" / "libs" / "resume_and_cover_builder"
        global_config.STRINGS_MODULE_RESUME_PATH = str(base_dir / "resume_prompt" / "strings_feder-cr.py")
        global_config.STRINGS_MODULE_RESUME_JOB_DESCRIPTION_PATH = str(base_dir / "resume_job_description_prompt" / "strings_feder-cr.py")
        global_config.STRINGS_MODULE_COVER_LETTER_JOB_DESCRIPTION_PATH = str(base_dir / "cover_letter_prompt" / "strings_feder-cr.py")
        global_config.STRINGS_MODULE_NAME = "strings_feder_cr"
        global_config.STYLES_DIRECTORY = str(base_dir / "resume_style")
        global_config.API_KEY = request.openai_api_key or settings.openai_api_key

        # Ensure the log directory exists and set LOG_OUTPUT_FILE_PATH
        log_dir = base_dir / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        global_config.LOG_OUTPUT_FILE_PATH = log_dir

        # Load the base resume from JSON payload
        resume_object = Resume(**request.resume_data)

        # Setup styles
        style_manager = StyleManager()
        style_manager.set_selected_style(request.style_name)

        # Initialize generators
        resume_generator = ResumeGenerator()
        resume_generator.set_resume_object(resume_object)

        # Generate HTML (no browser needed)
        style_path = style_manager.get_style_path()
        if request.job_description:
            html_content = resume_generator.create_resume_job_description_text(style_path, request.job_description)
        else:
            html_content = resume_generator.create_resume(style_path)

        # Convert HTML → PDF using WeasyPrint (no Chrome/Selenium required)
        from weasyprint import HTML
        pdf_bytes = HTML(string=html_content).write_pdf()

        return Response(content=pdf_bytes, media_type="application/pdf")

    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

