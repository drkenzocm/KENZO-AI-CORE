"""Application settings loaded from environment variables."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration. Secrets must never be committed to the repository."""

    app_name: str = "KENZO AI CORE"
    environment: str = "development"
    log_level: str = "INFO"
    host: str = "127.0.0.1"
    port: int = 8000
    # Persistent store; point this at a mounted volume in deploy.
    db_path: str = "data/kenzo_ai_core.db"
    # Bearer tokens come from the deploy provider's secret store, never Git/chat.
    # api_bearer_token protects /api/v1/*; mcp_bearer_token protects POST /mcp
    # (falls back to the API token when unset). In production, endpoints stay
    # closed (503) until a token is configured.
    api_bearer_token: str = ""
    mcp_bearer_token: str = ""
    # Development only: allow unauthenticated MCP calls from localhost.
    mcp_allow_anonymous_local: bool = False
    # Optional OpenAI-compatible model endpoint; disabled until configured.
    llm_provider: str = "disabled"
    llm_base_url: str = "https://api.openai.com/v1"
    llm_model: str = ""
    llm_api_key: str = ""
    llm_timeout_seconds: int = 45

    model_config = SettingsConfigDict(
        env_prefix="KENZO_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
