# app/config.py
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database
    database_url: str = "sqlite:///./invoices.db"
    
    # LLM Configuration
    llm_model: str = "gpt-4.1"
    llm_api_key: Optional[str] = None
    llm_api_url: str = "https://api.openai.com/v1"
    
    # Email Configuration
    email_smtp_host: str = "smtp.example.com"
    email_smtp_port: int = 587
    email_smtp_user: Optional[str] = None
    email_smtp_password: Optional[str] = None
    email_use_tls: bool = True
    email_from: str = "noreply@example.com"
    
    # Logging
    log_level: str = "INFO"
    
    # Application
    app_name: str = "AI Invoice Automation"
    app_version: str = "1.0.0"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()