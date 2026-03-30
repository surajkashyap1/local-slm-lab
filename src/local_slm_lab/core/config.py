from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = Field(default="Local SLM Lab", alias="LOCAL_SLM_APP_NAME")
    ollama_base_url: str = Field(default="http://localhost:11434", alias="LOCAL_SLM_OLLAMA_BASE_URL")
    default_models: str = Field(default="qwen2.5:3b,gemma3:4b,mistral:7b", alias="LOCAL_SLM_DEFAULT_MODELS")
    results_db: Path = Field(default=Path("artifacts/benchmark_runs.sqlite3"), alias="LOCAL_SLM_RESULTS_DB")
    benchmark_suite_path: Path = Path("data/benchmark/prompts.yaml")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def default_model_list(self) -> list[str]:
        return [item.strip() for item in self.default_models.split(",") if item.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()

