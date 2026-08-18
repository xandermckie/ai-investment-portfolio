from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[4]
ENGINE_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(REPO_ROOT / ".env", ENGINE_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    live_trading: bool = False
    alpaca_api_key: str = ""
    alpaca_secret_key: str = ""
    fred_api_key: str = ""
    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-4o-mini"
    finnhub_api_key: str = ""
    sec_user_agent: str = "Aegis Research desk@example.com"
    paper_capital: float = 100_000.0
    cors_origins: str = "http://localhost:3000"
    data_dir: Path = Field(default_factory=lambda: REPO_ROOT / "data")

    @property
    def duckdb_path(self) -> Path:
        return self.data_dir / "aegis.duckdb"

    @property
    def sqlite_path(self) -> Path:
        return self.data_dir / "aegis.sqlite"

    @property
    def prompts_dir(self) -> Path:
        return ENGINE_ROOT / "prompts"

    @property
    def cors_origin_list(self) -> list[str]:
        return [part.strip() for part in self.cors_origins.split(",") if part.strip()]

    @property
    def has_alpaca(self) -> bool:
        return bool(self.alpaca_api_key and self.alpaca_secret_key)

    @property
    def has_fred(self) -> bool:
        return bool(self.fred_api_key)

    @property
    def has_llm(self) -> bool:
        return bool(self.openai_api_key)

    @property
    def has_finnhub(self) -> bool:
        return bool(self.finnhub_api_key)


def get_settings() -> Settings:
    return Settings()
