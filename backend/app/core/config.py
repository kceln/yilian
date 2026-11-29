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
    # 默认监听 0.0.0.0，允许同一局域网内其他设备（如 iPad）访问。
    # 若只想本机访问，可在 .env 中改回 127.0.0.1。
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # ---------- 数据库 ----------
    # 留空则回退到 SQLite（开发环境零配置）
    DATABASE_URL: str = ""

    # ---------- CORS ----------
    # 开发环境默认来源；局域网部署时按需追加 http://<局域网IP>:<端口>
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    # ---------- 前端静态资源 ----------
    # 生产环境托管前端 dist 目录的绝对路径。默认指向 backend 同级的 frontend/dist。
    # 若目录不存在则跳过静态挂载（仍可纯 API 运行）。
    STATIC_DIR: str = str(BASE_DIR.parent / "frontend" / "dist")

    # ---------- 日志 ----------
    LOG_LEVEL: str = "INFO"

    # ---------- 管理员认证 ----------
    # 初始管理员凭据。首次启动时若库中无该用户则自动创建。
    # 生产环境务必通过环境变量覆盖默认值；默认值仅用于本地开发，且不会写入代码库之外的任何文件。
    ADMIN_USERNAME: str = "admin"
    ADMIN_PASSWORD: str = ""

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
