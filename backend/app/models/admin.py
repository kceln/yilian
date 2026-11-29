"""内容管理后台模型：管理员账号与词汇审核日志。

设计要点
--------
1. **管理员是真正的账号，不是匿名 X-Client-Id**。`AdminUser` 存用户名与密码哈希，
   密码用 PBKDF2-SHA256（标准库 `hashlib.pbkdf2_hmac`）加盐哈希，**绝不存明文**。
   初始管理员凭据由环境变量 `ADMIN_USERNAME` / `ADMIN_PASSWORD` 提供，
   应用启动时若库中无该用户则创建；凭据本身不进版本库。
2. **审核 / 修改 / 发布 / 下架操作全部落日志**。`VocabularyReviewAuditLog` 每行记录
   一次管理动作，含操作人、动作类型、条目、变更前后关键字段快照与备注，保证可追溯。
3. 管理接口统一走 HTTP Basic Auth（`require_admin` 依赖），与学员的匿名
   `X-Client-Id` 完全隔离，普通学员无法访问管理接口。
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy import Enum as SqlEnum
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.base import TimestampMixin


class AdminRole(str, Enum):
    """管理员角色。当前仅超级管理员一种，预留扩展。"""

    SUPER_ADMIN = "super_admin"


class VocabularyAdminAction(str, Enum):
    """词汇管理动作类型。"""

    APPROVE = "approve"                 # 通过审核（暂不发布）
    PUBLISH = "publish"                 # 通过并发布
    REJECT = "reject"                   # 退回修改 / 标记不合格
    UNPUBLISH = "unpublish"             # 下架
    BATCH_PUBLISH = "batch_publish"     # 批量发布
    EDIT = "edit"                       # 修改词条内容
    MARK_REVIEW = "mark_review"         # 标记待复核


class AdminUser(TimestampMixin, Base):
    """管理员账号。密码只存哈希，不存明文。"""

    __tablename__ = "admin_users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(
        String(64), unique=True, nullable=False, comment="登录用户名"
    )
    password_hash: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="PBKDF2-SHA256 密码哈希，含盐"
    )
    role: Mapped[AdminRole] = mapped_column(
        SqlEnum(
            AdminRole,
            native_enum=False,
            length=32,
            values_callable=lambda items: [item.value for item in items],
            name="admin_role",
        ),
        nullable=False,
        default=AdminRole.SUPER_ADMIN,
        comment="管理员角色",
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default="1", comment="是否启用"
    )

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<AdminUser {self.username!r}>"


class VocabularyReviewAuditLog(Base):
    """词汇审核 / 编辑 / 发布 / 下架审计日志（只追加）。"""

    __tablename__ = "vocabulary_review_audit_logs"
    __table_args__ = (
        Index("ix_vocab_audit_item", "item_id", "created_at"),
        Index("ix_vocab_audit_admin", "admin_username", "created_at"),
        Index("ix_vocab_audit_action", "action", "created_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    item_id: Mapped[int | None] = mapped_column(
        ForeignKey("vocabulary_items.id", ondelete="SET NULL"),
        nullable=True,
        comment="关联条目；批量操作为空或按条记录",
    )
    admin_username: Mapped[str] = mapped_column(
        String(64), nullable=False, comment="操作管理员用户名"
    )
    action: Mapped[VocabularyAdminAction] = mapped_column(
        SqlEnum(
            VocabularyAdminAction,
            native_enum=False,
            length=32,
            values_callable=lambda items: [item.value for item in items],
            name="vocabulary_admin_action",
        ),
        nullable=False,
        comment="动作类型",
    )
    note: Mapped[str | None] = mapped_column(
        Text, nullable=True, comment="备注 / 退回原因 / 批量范围说明"
    )
    before_snapshot: Mapped[str | None] = mapped_column(
        Text, nullable=True, comment="变更前关键字段快照（JSON 字符串）"
    )
    after_snapshot: Mapped[str | None] = mapped_column(
        Text, nullable=True, comment="变更后关键字段快照（JSON 字符串）"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, comment="操作时间"
    )

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<VocabularyReviewAuditLog #{self.id} {self.action}>"
