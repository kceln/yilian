"""接口层公共依赖。"""

from __future__ import annotations

import re
from typing import Annotated

from fastapi import Header, HTTPException

# 浏览器端生成的匿名标识：UUID 或类似的 8—64 位字符
CLIENT_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{8,64}$")


def get_user_key(
    x_client_id: Annotated[
        str | None,
        Header(alias="X-Client-Id", description="匿名练习标识，由前端生成并持久化"),
    ] = None,
) -> str:
    """解析匿名练习标识。

    本阶段没有账号体系，用浏览器本地生成的标识区分「谁在练习」。
    它不是身份认证：换浏览器 / 清缓存就会变成新用户，也无法跨设备同步，
    这一点在设计文档与前端提示里都明确写出，避免被误当成登录态。
    """
    if x_client_id is None or not CLIENT_ID_PATTERN.match(x_client_id.strip()):
        raise HTTPException(
            status_code=400,
            detail="缺少有效的客户端标识（请求头 X-Client-Id），无法定位练习记录",
        )
    return x_client_id.strip()
