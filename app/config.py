from pydantic import BaseModel
import os
from dotenv import load_dotenv

# تحميل المتغيرات من .env
load_dotenv()

class Settings(BaseModel):
    # Database
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./vocabulary.db")
    
    # Security
    secret_key: str = os.getenv("SECRET_KEY", "your-secret-key-change-this")
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Admin
    admin_default_id: str = os.getenv("ADMIN_DEFAULT_ID", "ADMIN2026")

settings = Settings()
