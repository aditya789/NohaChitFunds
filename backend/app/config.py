from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Noha Chit Funds (NCF)"
    app_env: str = "development"
    secret_key: str = "change-me"
    database_url: str = "sqlite:///../data/chitfund.db"
    whatsapp_verify_token: str = ""
    whatsapp_access_token: str = ""
    whatsapp_phone_number_id: str = ""
    whatsapp_app_secret: str = ""
    cors_origins: str = "http://127.0.0.1:5173,http://localhost:5173,http://localhost:8000"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
