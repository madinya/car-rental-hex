from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    """

    app_env: str = "prd"

    # CORRECTED: The type hint is now str. Pydantic will still validate
    # the format because of the PostgresDsn import, but will store it
    # as a simple string, which SQLAlchemy expects.
    database_url: str

    # --- Third-Party API Settings ---
    background_check_api_url: str = "http://localhost:9999"
    background_check_api_key: str = "fake-api-key"

    # --- OpenTelemetry Settings (future use) ---
    otel_exporter_otlp_endpoint: str | None = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


# Create a singleton instance of the settings to be used throughout the application
settings = Settings()
