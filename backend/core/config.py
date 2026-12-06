from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # DB Connections - Vienen de .env
    ECOMMERCE_DB_URL: str
    BOT_RAG_DB_URL: str
    
    # Redis
    REDIS_URL: str
    
    # ML Model
    LOCAL_EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    
    # APIs
    WHATSAPP_VERIFY_TOKEN: str
    WHATSAPP_TOKEN: str
    WHATSAPP_PHONE_ID: str
    DEEPSEEK_API_KEY: str
    GEMINI_API_KEY: str = ""
    ELEVENLABS_API_KEY: str = ""
    ELEVENLABS_VOICE_ID: str = "nPczCjzI2devNBz1zQrb"  # voice ID is not a secret
    ELEVENLABS_MODEL_ID: str = "eleven_turbo_v2_5"  # model ID is not a secret
    APP_URL: str = "http://localhost:8000"
    IOT_DEVICE_TOKEN: str
    IOT_DEVICE_ID: str = "ESP32-TOTEM-01"
    PRIVACY_CONTACT_EMAIL: str = ""

    # BNB QR Simple (Golden Master QrBNB)
    BNB_ENVIRONMENT: str = "production"
    BNB_MOCK_MODE: bool = False
    BNB_ACCOUNT_ID: str = ""  # MUST be set in .env
    BNB_AUTH_ID: str = ""  # MUST be set in .env
    BNB_CURRENCY: str = "BOB"
    BNB_DESTINATION_ACCOUNT: str = "1"
    BNB_QR_EXPIRATION_DAYS: int = 1
    BNB_TOKEN_CACHE_TTL: int = 3000
    BNB_SANDBOX_AUTH_URL: str = "http://test.bnb.com.bo/ClientAuthentication.API/api/v1"
    BNB_SANDBOX_QR_URL: str = "http://test.bnb.com.bo/QRSimple.API/api/v1"
    BNB_PROD_AUTH_URL: str = "https://marketapi.bnb.com.bo/ClientAuthentication.API/api/v1"
    BNB_PROD_QR_URL: str = "https://marketapi.bnb.com.bo/QRSimple.API/api/v1"
    # Demo & Mock Metrics Toggle (False = 100% real database metrics)
    DEMO_ENRICHED_METRICS: bool = False

    # Dashboard Authentication & Session
    DASHBOARD_USERNAME: str = "admin"
    DASHBOARD_PASSWORD: str
    DASHBOARD_SECRET_KEY: str

    # Cloudinary Integration
    CLOUDINARY_CLOUD_NAME: str = "dikmdnsxy"
    CLOUDINARY_UPLOAD_PRESET: str = "gymcontrol_unsigned"

    @field_validator("IOT_DEVICE_TOKEN")
    @classmethod
    def require_strong_iot_token(cls, value: str) -> str:
        if len(value) < 48 or not value.isascii() or not all(
            character.isalnum() or character in "-_" for character in value
        ):
            raise ValueError("IOT_DEVICE_TOKEN must contain at least 48 characters; run ./start-local.sh")
        return value

    @field_validator("DASHBOARD_PASSWORD")
    @classmethod
    def require_strong_dashboard_password(cls, value: str) -> str:
        if len(value) < 24 or value.lower() in {"volobot2026", "volito-local", "admin"}:
            raise ValueError("DASHBOARD_PASSWORD must contain at least 24 characters; run ./start-local.sh")
        return value

    @field_validator("DASHBOARD_SECRET_KEY")
    @classmethod
    def require_strong_dashboard_secret(cls, value: str) -> str:
        if len(value) < 48 or not value.isascii():
            raise ValueError("DASHBOARD_SECRET_KEY must contain at least 48 ASCII characters; run ./start-local.sh")
        return value

settings = Settings()
