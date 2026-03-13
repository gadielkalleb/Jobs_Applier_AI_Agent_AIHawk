from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class AppSettings(BaseSettings):
    # App General Settings
    app_title: str = "Vaga Automática API Clone"
    app_description: str = "API for generating highly tailored CVs and Cover Letters via AIHawk."
    app_version: str = "1.0.0"
    debug: bool = Field(default=False, env="DEBUG")
    
    # Logging configuration
    log_level: str = "ERROR"
    log_selenium_level: int = 40  # Python logging ERROR level = 40
    log_to_file: bool = False
    log_to_console: bool = False

    # AIHawk core defaults
    minimum_wait_time_in_seconds: int = 60
    job_applications_dir: str = "job_applications"
    job_suitability_score: int = 7
    job_max_applications: int = 5
    job_min_applications: int = 1

    # LLM Settings
    llm_model_type: str = "openai"
    llm_model: str = "gpt-4o-mini"
    llm_api_url: str = ""
    openai_api_key: str = "" # Used as default if not passed via payload

    # Supabase Settings
    supabase_url: str = ""
    supabase_key: str = ""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = AppSettings()
