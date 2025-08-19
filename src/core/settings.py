"""
Settings and configuration management
"""
import os
from typing import Optional
from pydantic import BaseSettings
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Settings(BaseSettings):
    # OpenAI Configuration
    openai_api_key: Optional[str] = None
    
    # Supabase Configuration
    supabase_url: Optional[str] = None
    supabase_key: Optional[str] = None
    
    # Firebase Configuration
    firebase_credentials_path: Optional[str] = None
    
    # App Configuration
    app_name: str = "Task Manager"
    debug_mode: bool = False
    
    class Config:
        env_file = ".env"
        case_sensitive = False
    
    @property
    def has_openai_api(self) -> bool:
        return bool(self.openai_api_key)
    
    @property
    def has_supabase_config(self) -> bool:
        return bool(self.supabase_url and self.supabase_key)
    
    @property
    def has_firebase_config(self) -> bool:
        return bool(self.firebase_credentials_path and os.path.exists(self.firebase_credentials_path))

# Global settings instance
settings = Settings()