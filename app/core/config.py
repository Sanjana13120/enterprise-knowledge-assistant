from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "Enterprise Knowledge Assistant"
    APP_ENV: str = "development"
    DEBUG: bool = True
    DATABASE_URL : str
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    RETRIEVAL_DISTANCE_THRESHOLD: float = 0.50

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()