from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "Travel Planner API"
    DATABASE_URL: str = "sqlite:///./travel_planner.db"
    ART_INSTITUTE_BASE_URL: str = "https://api.artic.edu/api/v1"
    CACHE_TTL_SECONDS: int = 300  

    class Config:
        env_file = ".env"


settings = Settings()
