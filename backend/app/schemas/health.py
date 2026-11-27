"""系统 / 健康检查相关的数据结构。"""

from pydantic import BaseModel, Field


class HealthData(BaseModel):
    """GET /api/v1/health 的 data 字段。"""

    status: str = Field(description="服务健康状态")
    project: str = Field(description="项目名称")


class DatabaseInfo(BaseModel):
    """数据库状态（连接串已脱敏）。"""

    connected: bool = Field(description="是否连接成功")
    dialect: str = Field(description="数据库类型")
    url_masked: str = Field(description="脱敏后的连接串")
    error: str | None = Field(default=None, description="连接失败原因")


class ProjectInfo(BaseModel):
    """GET /api/v1/ 的项目基本信息。"""

    name: str
    name_cn: str
    version: str
    environment: str
    api_prefix: str
    docs_url: str
    database: DatabaseInfo
