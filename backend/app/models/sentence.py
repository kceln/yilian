"""句子级翻译练习模型。

设计要点
--------
1. 句子练习与「整段翻译题库」是两套独立流程：题库（TranslationQuestion /
   TranslationAttempt）是整段翻译 + AI 批改；本模块是**逐句翻译 + 用户自评**，
   不做任何自动判分，因此不复用题库的 attempt / grading 表，避免语义混淆。

2. 句子来源是 `ArticleSentence`（已发布文章的中英对照句）。练习条目
   `SentencePracticeItem` 保存**句子内容快照**（中英原文、文章 id、来源标签），
   这样即使文章后续调整，历史练习记录仍能原样展示当时练的是什么。

3. 提交记录 `SentenceSubmission` **草稿可更新、提交即冻结**：提交后不再允许
   覆盖，重新练习会新建一条记录，历史提交永不被冲掉。用户译文与自评一起冻结。

4. 自评（掌握 / 基本理解 / 需要复习）是本模块独立的评价维度，与词汇背诵的
   `Rating`、专项练习的自动判分 `is_correct` 完全分离，不写进 `VocabularyReviewLog`，
   避免污染词汇复习算法与错词本。

5. 用户身份沿用匿名 `user_key`（浏览器 X-Client-Id），不新增账号体系；
   所有查询按 user_key 隔离，越权访问视为不存在。
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum

from sqlalchemy import (
    JSON,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy import Enum as SqlEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.base import TimestampMixin


class SentenceDirection(str, Enum):
    """翻译方向。"""

    EN_TO_ZH = "en_to_zh"
    ZH_TO_EN = "zh_to_en"


class SentenceSelfRating(str, Enum):
    """句子自评：掌握 / 基本理解 / 需要复习。"""

    MASTERED = "mastered"
    UNDERSTOOD = "understood"
    NEED_REVIEW = "need_review"


class SentenceSubmissionStatus(str, Enum):
    """提交状态：草稿 / 已提交。"""

    DRAFT = "draft"
    SUBMITTED = "submitted"


class SentenceSessionStatus(str, Enum):
    """会话状态。"""

    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ABANDONED = "abandoned"


def _enum_column(enum_cls: type[Enum], name: str, *, default=None, nullable=False):
    """统一的枚举列定义：存 VARCHAR，不用数据库原生 ENUM（与全站一致）。"""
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


class SentencePracticeSession(TimestampMixin, Base):
    """一次句子练习会话（一批句子）。"""

    __tablename__ = "sentence_practice_sessions"
    __table_args__ = (
        Index("ix_sentence_sessions_uk_created", "user_key", "created_at"),
        Index("ix_sentence_sessions_uk_status", "user_key", "status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_key: Mapped[str] = mapped_column(
        String(64), nullable=False, index=True, comment="匿名练习标识"
    )
    direction: Mapped[SentenceDirection] = _enum_column(
        SentenceDirection, "sentence_direction"
    )
    scope: Mapped[dict | None] = mapped_column(
        JSON, nullable=True, comment="筛选条件快照（级别/主题/来源）"
    )
    mode: Mapped[str] = mapped_column(
        String(16), nullable=False, default="random", comment="出题顺序：random / sequential"
    )
    total: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, comment="会话包含的句子数"
    )
    status: Mapped[SentenceSessionStatus] = _enum_column(
        SentenceSessionStatus, "sentence_session_status",
        default=SentenceSessionStatus.IN_PROGRESS,
    )
    finished_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, comment="完成时间"
    )

    items: Mapped[list["SentencePracticeItem"]] = relationship(
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="SentencePracticeItem.position",
    )

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<SentencePracticeSession #{self.id} {self.direction}>"


class SentencePracticeItem(Base):
    """会话中的一个句子题面（含内容快照）。"""

    __tablename__ = "sentence_practice_items"
    __table_args__ = (
        UniqueConstraint("session_id", "position", name="uq_sentence_session_position"),
        Index("ix_sentence_items_sentence", "sentence_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    session_id: Mapped[int] = mapped_column(
        ForeignKey("sentence_practice_sessions.id", ondelete="CASCADE"),
        nullable=False,
        comment="所属会话",
    )
    position: Mapped[int] = mapped_column(
        Integer, nullable=False, comment="题目在会话中的顺序"
    )
    sentence_id: Mapped[int] = mapped_column(
        Integer, nullable=False, comment="源句子 id（内容已快照，此列用于追溯）"
    )
    article_id: Mapped[int] = mapped_column(
        Integer, nullable=False, comment="来源文章 id（快照）"
    )
    english_text: Mapped[str] = mapped_column(Text, nullable=False, comment="英文原文快照")
    chinese_text: Mapped[str] = mapped_column(Text, nullable=False, comment="中文原文快照")
    explanation: Mapped[str | None] = mapped_column(
        Text, nullable=True, comment="翻译思路快照"
    )
    article_title: Mapped[str] = mapped_column(
        String(200), nullable=False, comment="来源文章标题快照"
    )
    source_label: Mapped[str] = mapped_column(
        String(200), nullable=False, comment="来源说明快照"
    )
    vocab_hints: Mapped[list | None] = mapped_column(
        JSON, nullable=True, comment="本句重点词汇提示快照（item_id/文本/释义/词性）"
    )

    session: Mapped[SentencePracticeSession] = relationship(back_populates="items")

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<SentencePracticeItem #{self.id} pos={self.position}>"


class SentenceSubmission(TimestampMixin, Base):
    """一句的提交记录（用户译文 + 自评）。草稿可更新，提交后冻结。"""

    __tablename__ = "sentence_submissions"
    __table_args__ = (
        Index("ix_sentence_submissions_uk_status", "user_key", "status"),
        Index("ix_sentence_submissions_uk_item", "user_key", "session_item_id"),
        Index("ix_sentence_submissions_uk_created", "user_key", "created_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_key: Mapped[str] = mapped_column(
        String(64), nullable=False, index=True, comment="匿名练习标识"
    )
    session_id: Mapped[int] = mapped_column(
        ForeignKey("sentence_practice_sessions.id", ondelete="CASCADE"),
        nullable=False,
        comment="所属会话",
    )
    session_item_id: Mapped[int] = mapped_column(
        ForeignKey("sentence_practice_items.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="会话条目",
    )
    user_translation: Mapped[str] = mapped_column(
        Text, nullable=False, default="", server_default="", comment="用户译文"
    )
    self_rating: Mapped[SentenceSelfRating | None] = _enum_column(
        SentenceSelfRating, "sentence_self_rating", nullable=True
    )
    status: Mapped[SentenceSubmissionStatus] = _enum_column(
        SentenceSubmissionStatus, "sentence_submission_status",
        default=SentenceSubmissionStatus.DRAFT,
    )
    submitted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, comment="提交时间，草稿为空"
    )

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<SentenceSubmission #{self.id} {self.status}>"
