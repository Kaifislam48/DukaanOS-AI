from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "DukaanOS AI"
    app_env: str = "development"

    database_url: str = (
        "postgresql+psycopg://dukaanos:"
        "dukaanos_demo@localhost:5432/dukaanos"
    )

    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5:3b"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


settings = Settings()