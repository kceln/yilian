"""通用数据结构：分页容器等。"""

from typing import Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class PageData(BaseModel, Generic[T]):
    """统一分页返回体。

    前端只需读 items / total / page / page_size 四个字段，
    页码越界时 items 为空数组，total 仍返回真实总数（便于前端纠正页码）。
    """

    items: list[T] = Field(default_factory=list, description="当前页数据")
    total: int = Field(default=0, description="符合条件的总记录数")
    page: int = Field(default=1, description="当前页码，从 1 开始")
    page_size: int = Field(default=10, description="每页数量")
    pages: int = Field(default=0, description="总页数")
