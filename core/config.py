import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """
    Central configuration for the application.
    Settings are loaded from environment variables or a .env file.
    """
    PROJECT_NAME: str = "Task Management API"
    API_V1_STR: str = "/api/v1"

    # Database settings
    # The default uses a local SQLite database file.
    # For production, you should set a DATABASE_URL environment variable.
    # Example for PostgreSQL: "postgresql://user:password@host:port/dbname"
    DATABASE_URL: str = os.environ.get("DATABASE_URL", "sqlite:///./task_manager.db")

    # JWT settings
    SECRET_KEY: str = "your-super-secret-key-that-should-be-in-a-dotenv-file"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days

    # Email settings (mocked for this example)
    EMAIL_HOST: str = "smtp.example.com"
    EMAIL_PORT: int = 587
    EMAIL_USER: str = "user@example.com"
    EMAIL_PASSWORD: str = "your-email-password"
    EMAIL_FROM: str = "noreply@taskmanager.com"

    # Celery settings
    # For production, use a robust message broker like RabbitMQ or Redis.
    CELERY_BROKER_URL: str = os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379/0")
    CELERY_RESULT_BACKEND: str = os.environ.get("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")

    class Config:
        case_sensitive = True
        # If you use a .env file, pydantic-settings will load it automatically.
        # env_file = ".env"

settings = Settings()