from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT_DIR = Path(__file__).resolve().parents[3]
BACKEND_DIR = Path(__file__).resolve().parents[2]
ML_DIR = BACKEND_DIR / "ml"
MODELS_DIR = ML_DIR / "models"
ML_DATA_DIR = ML_DIR / "data"
PROJECT_DATA_DIR = ROOT_DIR / "data"
UPLOADS_DIR = BACKEND_DIR / "uploads"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BACKEND_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "AI CropGuard"
    frontend_port: int = 5175
    backend_port: int = 8002
    api_url: str = "http://127.0.0.1:8002"
    database_url: str = "sqlite:///./cropguard.db"
    cors_origins: str = "http://localhost:5175"
    scenario: str = "normal"
    max_upload_bytes: int = 5 * 1024 * 1024

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def sqlite_path(self) -> Path:
        if self.database_url.startswith("sqlite:///"):
            raw = self.database_url.replace("sqlite:///", "", 1)
            path = Path(raw)
            if not path.is_absolute():
                return BACKEND_DIR / path
            return path
        return BACKEND_DIR / "cropguard.db"


settings = Settings()
MODELS_DIR.mkdir(parents=True, exist_ok=True)
ML_DATA_DIR.mkdir(parents=True, exist_ok=True)
PROJECT_DATA_DIR.mkdir(parents=True, exist_ok=True)
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
