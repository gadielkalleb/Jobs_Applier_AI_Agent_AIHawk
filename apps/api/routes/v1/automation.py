from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from apps.api.core.config import settings
import traceback

class SelfHealingRequest(BaseModel):
    page_url: str = Field(..., description="The URL of the webpage that failed.")
    failed_selector_name: str = Field(..., description="A semantic name of what we were looking for. e.g., 'Easy Apply Button'")
    html_snippet: str = Field(..., description="The chunk of HTML around the failed element, or the body if not huge.")
    openai_api_key: Optional[str] = None

class SelfHealingResponse(BaseModel):
    new_css_selector: str
    confidence_score: int
    reasoning: str

router = APIRouter()

@router.post("/self-heal-selector", response_model=SelfHealingResponse)
async def analyze_broken_selector(request: SelfHealingRequest):
    """
    Receives a broken DOM context from the Chrome Extension where a hardcoded selector failed.
    Uses AI to analyze the DOM snippet and return the newly correct CSS selector.
    """
    try:
        api_key = request.openai_api_key or settings.openai_api_key
        if not api_key:
            raise ValueError("OpenAI API Key is required to run the self-healing algorithm.")

        llm = ChatOpenAI(model_name=settings.llm_model, openai_api_key=api_key, temperature=0.0)
        structured_llm = llm.with_structured_output(SelfHealingResponse)

        # Prompt for recovering a broken selector
        system_prompt = """
        You are an expert Automation Engineer and Web Scraper.
        A previously working CSS selector has broken due to a website DOM update. 
        Your goal is to inspect the newly provided HTML snippet and deduce a robust, reliable 
        CSS selector for the requested element. Prefer data-attributes, aria-labels, or robust 
        hierarchies over generic auto-generated react classes (e.g. avoid .css-1axwz2).

        Return ONLY the validated schema as instructed.
        """

        human_prompt = f"""
        Target Page URL: {request.page_url}
        Element we need to find: "{request.failed_selector_name}"
        Current HTML DOM Snippet:
        \n\n
        {request.html_snippet}
        """

        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", human_prompt)
        ])

        chain = prompt | structured_llm
        recovery_plan = chain.invoke({})

        return recovery_plan
    
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
