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
        # Load the base resume from JSON payload
        resume_object = Resume(**request.resume_data)

        # Setup styles
        style_manager = StyleManager()
        style_manager.set_selected_style(request.style_name)

        # Initialize generators
        resume_generator = ResumeGenerator()
        resume_generator.set_resume_object(resume_object)

        # Driver (required for HTML_to_PDF internally via chrome_utils)
        # Note: In a true robust SaaS setting we should avoid spinning up Chrome for PDF gen 
        # and instead use wkhtmltopdf or equivalent, but we stick to the AIHawk engine for now.
        driver = init_browser()

        # Build facade
        resume_facade = ResumeFacade(
            api_key=request.openai_api_key,
            style_manager=style_manager,
            resume_generator=resume_generator,
            resume_object=resume_object,
            output_path=Path("/tmp")
        )
        resume_facade.set_driver(driver)

        # Generate Tailored vs Base
        if request.job_description:
            # To avoid the AIHawk engine from accessing internet via url we mock the job description internally
            # We need to modify standard behavior slightly. AIHawk expects link_to_job(url).
            # But the facade generator create_resume_job_description_text directly accepts text
            style_path = style_manager.get_style_path()
            html_resume = resume_generator.create_resume_job_description_text(style_path, request.job_description)
            # This skips the ResumeFacade 'link_to_job' which scrapes it
            from apps.api.services.aihawk.utils.chrome_utils import HTML_to_PDF
            result_base64 = HTML_to_PDF(html_resume, driver)
            driver.quit()
        else:
            result_base64 = resume_facade.create_resume_pdf()

        pdf_data = base64.b64decode(result_base64)
        
        return Response(content=pdf_data, media_type="application/pdf")

    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
