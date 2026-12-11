"""Environment-driven settings shared by the API and worker processes."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    redis_url: str = "redis://localhost:6379/0"
    queue_name: str = "inference"

    job_timeout: int = 300       # seconds
    result_ttl: int = 3600       # keep successful results for 1 hour
    failure_ttl: int = 86400     # keep failures for 24 hours
    max_retries: int = 2

    hf_model_name: str = "distilbert-base-uncased-finetuned-sst-2-english"
    hf_task: str = "sentiment-analysis"

    log_level: str = "INFO"


settings = Settings()