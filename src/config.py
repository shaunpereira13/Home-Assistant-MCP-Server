import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import Optional

BASE_DIR = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    hass_url: str = Field(..., alias="HASS_URL")
    hass_token: str = Field(..., alias="HASS_TOKEN")
    mcp_api_key: Optional[str] = Field(None, alias="MCP_API_KEY")

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
