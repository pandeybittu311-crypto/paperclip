"""Application configuration (12-factor, env-driven)."""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    env: str = "dev"
    port: int = 8000

    # Leave as sqlite:// for zero-setup local dev; set a Supabase/Postgres URL in prod.
    database_url: str = "sqlite:///./mahadev.db"

    supabase_url: str = ""
    supabase_anon_key: str = ""
    supabase_service_role_key: str = ""
    supabase_jwt_secret: str = ""

    jwt_secret: str = "mahadev-dev-secret-change-me"
    jwt_expire_minutes: int = 1440

    ai_provider: str = "local"  # local | gemini | openai
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.0-flash"
    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-4o-mini"

    n8n_base_url: str = ""
    n8n_api_key: str = ""
    whatsapp_token: str = ""
    whatsapp_phone_id: str = ""
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_pass: str = ""

    rate_limit_per_minute: int = 120


@lru_cache
def get_settings() -> Settings:
    return Settings()
