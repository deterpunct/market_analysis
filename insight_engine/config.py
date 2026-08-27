from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    dashscope_api_key: str = ""
    llm_model_planner: str = "qwen-plus"
    llm_model_analyst: str = "qwen-plus"
    llm_model_fast: str = "qwen-turbo"
    use_mock_llm: bool = False

    @property
    def base_dir(self) -> Path:
        return Path(__file__).resolve().parent

    @property
    def samples_dir(self) -> Path:
        return self.base_dir / "data" / "samples"

    @property
    def reports_dir(self) -> Path:
        path = self.base_dir / "reports"
        path.mkdir(parents=True, exist_ok=True)
        return path


settings = Settings()
