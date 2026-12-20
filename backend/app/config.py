from pathlib import Path
from pydantic_settings import BaseSettings


ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    app_name: str = "WasteLens AI"
    database_url: str = f"sqlite:///{ROOT / 'backend' / 'wastelens.db'}"
    upload_dir: Path = ROOT / "backend" / "uploads"
    model_dir: Path = ROOT / "backend" / "ai" / "models"
    ai_confidence_threshold: float = 0.55
    max_upload_bytes: int = 10 * 1024 * 1024
    cors_origins: str = "http://localhost:5173,http://localhost:3000,https://wastelens-ai-omega.vercel.app"
    api_key: str | None = None

    @property
    def cors_list(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]


settings = Settings()
settings.upload_dir.mkdir(parents=True, exist_ok=True)
settings.model_dir.mkdir(parents=True, exist_ok=True)
