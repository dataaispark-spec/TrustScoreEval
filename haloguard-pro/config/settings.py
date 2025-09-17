import os
from typing import List

class Settings:
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", 8000))
    WORKERS: int = int(os.getenv("WORKERS", 4))
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE: str = os.getenv("LOG_FILE", "/app/logs/haloguard.log")
    DEFAULT_DOMAIN: str = os.getenv("DEFAULT_DOMAIN", "general")
    AUTO_CORRECT_DOMAINS: List[str] = [
        d.strip() for d in os.getenv("AUTO_CORRECT_DOMAINS", "medical,legal,finance").split(",") if d.strip()
    ]

settings = Settings()
