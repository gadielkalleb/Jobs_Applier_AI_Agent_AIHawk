from typing import Optional
from langchain_core.prompts import ChatPromptTemplate
from apps.api.services.aihawk.resume_schemas.resume import Resume
from apps.api.services.aihawk.libs.llm_manager import AIAdapter
from apps.api.core.config import settings

class ProfileParser:
    """
    Service responsible for converting raw data (PDF text or structural JSON from LinkedIn)
    into the canonical strict 'Resume' Pydantic schema using structured LLM outputs.
    """

    def __init__(self, api_key: Optional[str] = None):
        """Initialize the Parser checking for valid API Key."""
        self.api_key = api_key or settings.openai_api_key
        if not self.api_key:
            raise ValueError("OpenAI API Key is missing. Either supply it on request or via the .env file.")
        
        # Load adapter logic from AIHawk's core LLM manager
        # Since we just extract config variables as expected by AIAdapter
        from config import LLM_MODEL_TYPE, LLM_MODEL, LLM_API_URL
        config_dict = {
            "LLM_MODEL_TYPE": LLM_MODEL_TYPE,
            "LLM_MODEL": LLM_MODEL, 
            "LLM_API_URL": LLM_API_URL
        }
        # In AIHawk AIAdapter receives a config dictionary and api key
        # AIAdapter instantiates the base model according to type, e.g., OpenAI.
        # But wait! AIHawk's AIAdapter reads from an old `cfg` format or hardcoded constants. 
        # Actually in `llm_manager.py` it reads from its own imports `cfg.LLM_MODEL`.
        # To avoid fighting their adapter logic and ensure clean extraction via structured outputs, it might be safer to instantiate the ChatOpenAI client directly here for the specific use case of parsing mapping.
        
        from langchain_openai import ChatOpenAI
        # Using a reliable model capable of parsing functions (structured output)
        self.llm = ChatOpenAI(model_name="gpt-4o-mini", openai_api_key=self.api_key, temperature=0.0)

    def parse_from_text(self, raw_text: str) -> Resume:
        """
        Parses unstructured text (like PDF dumps or raw DOM) into the definitive Resume Schema.
        We instruct the LLM to map the fields rigorously.
        """
        parser_system_prompt = """
        You are an expert HR Data Extractor. 
        Your task is to receive raw unstructured data from a candidate's profile, resume, or LinkedIn export, 
        and map it meticulously into the provided JSON schema. Ensure fields are correctly categorized 
        (e.g., separating educational details from work experience). 
        If some fields like 'skills_acquired' cannot be found directly, extrapolate them implicitly from the job description text.
        """
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", parser_system_prompt),
            ("human", "Here is the raw data: \n\n{raw_data}")
        ])

        structured_llm = self.llm.with_structured_output(Resume)
        
        chain = prompt | structured_llm

        parsed_resume = chain.invoke({"raw_data": raw_text})
        
        return parsed_resume
