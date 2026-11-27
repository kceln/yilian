"""应用配置。

所有可变配置一律通过环境变量或 .env 读取，代码中不出现任何真实密码 / 密钥。
"""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/ 目录的绝对路径：app/core/config.py -> app -> backend
BASE_DIR = Path(__file__).resolve().parents[2]

DEFAULT_SQLITE_URL = f"sqlite:///{(BASE_DIR / 'yilian_cet.db').as_posix()}"


class Settings(BaseSettings):
    """全局配置对象，由 pydantic-settings 负责校验与类型转换。"""

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ---------- 应用 ----------
    PROJECT_NAME: str = "YiLian CET"
    PROJECT_NAME_CN: str = "译练 CET"
    VERSION: str = "0.1.0"
    API_V1_PREFIX: str = "/api/v1"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    # ---------- 服务 ----------
    HOST: str = "127.0.0.1"
    PORT: int = 8000

    # ---------- 数据库 ----------
    # 留空则回退到 SQLite（开发环境零配置）
    DATABASE_URL: str = ""

    # ---------- CORS ----------
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    # ---------- 日志 ----------
    LOG_LEVEL: str = "INFO"

    @property
    def database_url(self) -> str:
        """实际使用的数据库连接串。"""
        return self.DATABASE_URL.strip() or DEFAULT_SQLITE_URL

    @property
    def is_sqlite(self) -> bool:
        return self.database_url.startswith("sqlite")

    @property
    def cors_origins(self) -> list[str]:
        return [item.strip() for item in self.CORS_ORIGINS.split(",") if item.strip()]


@lru_cache
def get_settings() -> Settings:
    """带缓存的配置单例，避免重复读取 .env。"""
    return Settings()


settings = get_settings()
