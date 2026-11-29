"""管理员账号服务与认证依赖。

管理员走 HTTP Basic Auth（``Authorization: Basic base64(user:pass)``），
与学员的匿名 ``X-Client-Id`` 完全隔离。校验逻辑：
- 解析 Basic 头 → 取出用户名 / 密码；
- 按用户名查 ``AdminUser``，用 PBKDF2 恒定时间比对密码；
- 账号必须启用（is_active），否则拒绝。
任何失败都返回 401，不泄露「用户名是否存在」的细节。

初始管理员凭据来自环境变量 ``ADMIN_USERNAME`` / ``ADMIN_PASSWORD``，
在应用启动时（lifespan）调用 ``ensure_initial_admin`` 落库（仅存哈希）。
"""

from __future__ import annotations

import base64
import binascii
import secrets

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import hash_password, verify_password
from app.db.session import get_db
from app.models.admin import AdminRole, AdminUser

_basic_scheme = HTTPBasic(auto_error=False)


def ensure_initial_admin(db: Session) -> AdminUser | None:
    """应用启动时确保存在初始管理员。

    只有当环境变量 ``ADMIN_PASSWORD`` 非空时才创建 / 更新；
    为空则跳过（避免用一个公开默认密码静默建号）。
    """
    username = settings.ADMIN_USERNAME.strip()
    password = settings.ADMIN_PASSWORD
    if not username or not password:
        return None

    admin = db.scalar(select(AdminUser).where(AdminUser.username == username))
    if admin is None:
        admin = AdminUser(
            username=username,
            password_hash=hash_password(password),
            role=AdminRole.SUPER_ADMIN,
            is_active=True,
        )
        db.add(admin)
        db.flush()
    return admin


def _decode_basic(authorization: str | None) -> tuple[str, str] | None:
    if not authorization:
        return None
    try:
        scheme, _, encoded = authorization.partition(" ")
        if scheme.lower() != "basic":
            return None
        raw = base64.b64decode(encoded.strip(), validate=True).decode("utf-8")
    except (binascii.Error, UnicodeDecodeError, ValueError):
        return None
    username, sep, password = raw.partition(":")
    if not sep:
        return None
    return username, password


def authenticate_admin(db: Session, username: str, password: str) -> AdminUser | None:
    """按用户名 / 密码校验管理员，成功返回 AdminUser，失败返回 None。"""
    admin = db.scalar(select(AdminUser).where(AdminUser.username == username))
    if admin is None or not admin.is_active:
        # 用一次假哈希比较，抹平「用户不存在」与「密码错误」的耗时差异
        verify_password(password, hash_password(secrets.token_urlsafe(12)))
        return None
    if not verify_password(password, admin.password_hash):
        return None
    return admin


def require_admin(
    credentials: HTTPBasicCredentials | None = Depends(_basic_scheme),
    db: Session = Depends(get_db),
) -> AdminUser:
    """FastAPI 依赖：校验管理员身份，未通过抛 401。"""
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="需要管理员身份（HTTP Basic 认证）",
            headers={"WWW-Authenticate": "Basic"},
        )
    admin = authenticate_admin(db, credentials.username, credentials.password)
    if admin is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="管理员用户名或密码错误",
            headers={"WWW-Authenticate": "Basic"},
        )
    return admin
