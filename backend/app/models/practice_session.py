"""真题专项练习会话模型（第十六阶段）。

与单题自由练习（TranslationQuestion + TranslationAttempt）是两条独立流程：

- 单题练习：从题目列表点开某一道题，逐题作答，每题一条 `TranslationAttempt`，
  草稿 / 提交 / 冻结 / 重练都以「题」为单位。
- 专项练习：按范围（四级 / 六级 / 来源 / 主题 / 年份场次）一次组卷多题，
  整套连续练习，有「完成进度」和「整套结果」，重练是对整组题目新建会话。

因此本模块新增会话（`PracticeSession`）+ 题面快照（`PracticeSessionItem`），
不复用 `TranslationAttempt`——否则无法表达「一套题」这个聚合概念。

不变式沿用全站约定：
1. **只追加不覆盖**：每次组卷都是新会话，重新练习生成独立 session_id，
   历史提交永不被冲掉。
2. **草稿可更新、提交即冻结**：题面译文草稿可反复保存，提交后只读。
3. **内容快照**：题面保存题目原文、来源、参考译文授权的快照，题目后续调整
   不影响历史记录展示。
4. **参考译文受授权控制**：`reference_translation_authorized` 快照决定提交后
   是否下发参考译文；未授权时只给说明，不给文本。
5. **不做 AI 批改 / 评分 / 生成译文**：本模块只做「逐题翻译 + 用户自评」。
6. **用户隔离**：所有查询以 `user_key` 为第一条件，越权一律 404。
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy import Enum as SqlEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.base import TimestampMixin


class PracticeSessionStatus(str, Enum):
    """专项练习会话状态。"""

    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ABANDONED = "abandoned"


class PracticeSessionItemStatus(str, Enum):
    """会话内单题作答状态。"""

    DRAFT = "draft"
    SUBMITTED = "submitted"


class PracticeSelfRating(str, Enum):
    """单题自评：掌握 / 基本理解 / 需要复习。"""

    MASTERED = "mastered"
    UNDERSTOOD = "understood"
    NEED_REVIEW = "need_review"


def _enum_column(enum_cls: type[Enum], name: str, *, default=None, nullable=False):
    return mapped_column(
        SqlEnum(
            enum_cls,
            native_enum=False,
            length=32,
            validate_strings=True,
            values_callable=lambda items: [item.value for item in items],
            name=name,
        ),
        nullable=nullable,
        default=default,
    )


class PracticeSession(TimestampMixin, Base):
    """一次真题 / 模拟题专项练习会话（一批题目）。"""

    __tablename__ = "practice_sessions"
    __table_args__ = (
        Index("ix_practice_sessions_uk_created", "user_key", "created_at"),
        Index("ix_practice_sessions_uk_status", "user_key", "status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_key: Mapped[str] = mapped_column(
        String(64), nullable=False, index=True, comment="匿名练习标识"
    )
    exam_type: Mapped[str | None] = mapped_column(
        String(16), nullable=True, comment="考试类型 cet4/cet6，null 表示不限"
    )
    source_type: Mapped[str] = mapped_column(
        String(32), nullable=False, comment="题目来源 past_exam/mock"
    )
    topic: Mapped[str | None] = mapped_column(
        String(32), nullable=True, comment="主题代码，null 表示不限"
    )
    scope: Mapped[dict | None] = mapped_column(
        JSON, nullable=True, comment="组卷筛选条件快照（级别/来源/主题/年份场次）"
    )
    mode: Mapped[str] = mapped_column(
        String(16), nullable=False, default="random", comment="出题顺序：random / sequential"
    )
    total: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, comment="会话包含的题目数"
    )
    status: Mapped[PracticeSessionStatus] = _enum_column(
        PracticeSessionStatus, "practice_session_status",
        default=PracticeSessionStatus.IN_PROGRESS,
    )
    finished_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, comment="完成时间"
    )

    items: Mapped[list["PracticeSessionItem"]] = relationship(
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="PracticeSessionItem.position",
    )

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<PracticeSession #{self.id} {self.source_type}>"


class PracticeSessionItem(Base):
    """会话中的一道题（含内容快照与作答状态）。"""

    __tablename__ = "practice_session_items"
    __table_args__ = (
        UniqueConstraint("session_id", "position", name="uq_practice_session_position"),
        Index("ix_practice_session_items_question", "question_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    session_id: Mapped[int] = mapped_column(
        ForeignKey("practice_sessions.id", ondelete="CASCADE"),
        nullable=False,
        comment="所属会话",
    )
    position: Mapped[int] = mapped_column(
        Integer, nullable=False, comment="题目在会话中的顺序"
    )
    question_id: Mapped[int] = mapped_column(
        Integer, nullable=False, comment="源题目 id（内容已快照，此列用于追溯）"
    )

    # ---------- 题目内容快照 ----------
    title: Mapped[str] = mapped_column(String(200), nullable=False, comment="题目标题快照")
    exam_type: Mapped[str] = mapped_column(String(16), nullable=False, comment="考试类型快照")
    source_type: Mapped[str] = mapped_column(String(32), nullable=False, comment="来源快照")
    exam_year: Mapped[int | None] = mapped_column(
        Integer, nullable=True, comment="真题年份快照，非真题为空"
    )
    exam_session: Mapped[str | None] = mapped_column(
        String(32), nullable=True, comment="考试批次快照"
    )
    topic: Mapped[str] = mapped_column(String(32), nullable=False, comment="主题快照")
    chinese_text: Mapped[str] = mapped_column(Text, nullable=False, comment="中文原文快照")
    source_name: Mapped[str] = mapped_column(String(200), nullable=False, comment="来源名称快照")
    reference_translation: Mapped[str | None] = mapped_column(
        Text, nullable=True, comment="参考译文快照（受授权控制下发）"
    )
    reference_translation_authorized: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default="0", comment="参考译文是否授权展示快照"
    )

    # ---------- 作答状态 ----------
    user_translation: Mapped[str] = mapped_column(
        Text, nullable=False, default="", server_default="", comment="用户译文（草稿可更新，提交后冻结）"
    )
    status: Mapped[PracticeSessionItemStatus] = _enum_column(
        PracticeSessionItemStatus, "practice_session_item_status",
        default=PracticeSessionItemStatus.DRAFT,
    )
    self_rating: Mapped[PracticeSelfRating | None] = _enum_column(
        PracticeSelfRating, "practice_self_rating", nullable=True
    )
    submitted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, comment="提交时间，草稿为空"
    )

    session: Mapped[PracticeSession] = relationship(back_populates="items")

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<PracticeSessionItem #{self.id} pos={self.position}>"
