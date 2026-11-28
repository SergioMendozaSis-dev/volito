from pydantic_settings import BaseSettings, SettingsConfigDict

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
    IOT_DEVICE_TOKEN: str = "volobot-secret-2026"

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
    DASHBOARD_PASSWORD: str = "volobot2026"
    DASHBOARD_SECRET_KEY: str = "darkosync-secure-dashboard-cookie-secret-2026"

    # Cloudinary Integration
    CLOUDINARY_CLOUD_NAME: str = "dikmdnsxy"
    CLOUDINARY_UPLOAD_PRESET: str = "gymcontrol_unsigned"

settings = Settings()
