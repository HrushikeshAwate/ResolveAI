from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "ResolveAI"
    app_env: str = "development"

    # These defaults make a first-run local demo possible. Set APP_DEMO_MODE=false
    # and supply real service settings for a shared deployment.
    demo_mode: bool = True
    jwt_secret_key: str = "resolveai-local-demo-secret"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "resolveai"
    postgres_user: str = "resolveai"
    postgres_password: str = ""
    database_url_override: str | None = None

    document_storage_path: str = "storage/documents"

    chroma_storage_path: str = "storage/chroma"

    rag_distance_threshold: float = 0.9

    gemini_api_key: str | None = None
    gemini_model: str = "gemini-3.5-flash-lite"
    gemini_timeout_ms: int = 120000
    
    model_config = SettingsConfigDict(
        env_file="../.env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def database_url(self) -> str:
        if self.database_url_override:
            return self.database_url_override
        if self.demo_mode:
            return "sqlite:///storage/resolveai-demo.db"
        return (
            f"postgresql+psycopg2://"
            f"{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}"
            f"/{self.postgres_db}"
        )


settings = Settings()
