"""词汇学习模型：用户设置 / 掌握状态 / 学习会话 / 会话条目 / 复习日志。

设计要点
--------
1. **掌握状态与复习档位是两个独立概念**。`status`（new/learning/unfamiliar/
   familiar/mastered）描述「掌握得怎么样」，`step`（0–5）描述「间隔复习走到第几档」，
   二者不能混为一个字段。掌握状态由最近表现 + 档位共同决定（见复习算法）。
2. **复习日志只追加、可重放**。状态行是日志的计算结果，任何一条状态都可以从该
   用户该词的日志重放得到；每次作答一行日志，`client_event_id` 幂等去重。
3. **用户身份是匿名标识**。`user_key` 来自浏览器的 `X-Client-Id`，不是登录账号，
   不提供跨设备同步（进度导出 / 导入另做）。
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy import Enum as SqlEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.base import TimestampMixin
from app.models.practice import ExamType


class MasteryStatus(str, Enum):
    """五档掌握状态。"""

    NEW = "new"
    LEARNING = "learning"
    UNFAMILIAR = "unfamiliar"
    FAMILIAR = "familiar"
    MASTERED = "mastered"


class Rating(str, Enum):
    """复习评分：不认识 / 模糊 / 认识。"""

    FORGOT = "forgot"
    FUZZY = "fuzzy"
    KNOWN = "known"


class MasterySource(str, Enum):
    """掌握来源。"""

    ALGORITHM = "algorithm"
    MANUAL = "manual"


class WrongBookOverride(str, Enum):
    """错词本手动覆盖。"""

    PINNED = "pinned"
    EXCLUDED = "excluded"


class StudySessionKind(str, Enum):
    """学习会话类型。"""

    RECITE = "recite"
    DRILL = "drill"
    REVIEW = "review"


class StudySessionStatus(str, Enum):
    """学习会话状态。"""

    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ABANDONED = "abandoned"


class StudySessionItemStatus(str, Enum):
    """会话条目状态。"""

    PENDING = "pending"
    ANSWERED = "answered"
    SKIPPED = "skipped"


class StudyEventType(str, Enum):
    """复习日志事件类型。"""

    ANSWER = "answer"
    MARK_MASTERED = "mark_mastered"
    UNMARK_MASTERED = "unmark_mastered"


class GradingMode(str, Enum):
    """判分方式。"""

    AUTO = "auto"
    SELF = "self"


class ExerciseType(str, Enum):
    """八种练习方式。"""

    EN_TO_ZH = "en_to_zh"
    ZH_TO_EN = "zh_to_en"
    SPELLING = "spelling"
    MEANING_CHOICE = "meaning_choice"
    COLLOCATION = "collocation"
    CLOZE = "cloze"
    SYNONYM = "synonym"
    SENTENCE_TRANSLATION = "sentence_translation"


def _enum_column(enum_cls: type[Enum], name: str, *, default=None, nullable=True):
    """统一的枚举列定义：存 VARCHAR，不用数据库原生 ENUM。

    学习侧的评分 / 练习类型等字段允许为空（如跳过、手动标记等场景），
    因此默认 nullable=True，与内容侧的非空枚举不同。
    """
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


class UserStudySettings(TimestampMixin, Base):
    """每人一行的学习设置。"""

    __tablename__ = "user_study_settings"

    user_key: Mapped[str] = mapped_column(
        String(64), primary_key=True, comment="匿名学习标识"
    )
    target_exam_type: Mapped[ExamType] = _enum_column(
        ExamType, "exam_type", nullable=False, default=ExamType.CET4
    )
    daily_new_limit: Mapped[int] = mapped_column(
        Integer, nullable=False, default=20, comment="每日新词量（1–100）"
    )
    daily_review_limit: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, comment="每日复习上限（0 = 不限）"
    )

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<UserStudySettings {self.user_key}>"


class UserStudyGoal(TimestampMixin, Base):
    """每人一行的学习目标（第十七阶段）。

    轻量目标设置，与 `UserStudySettings`（复习算法参数）分开：
    目标是用户主动设定的每日计划量，不参与出题 / 复习算法，
    仅用于报告页与学习中心「目标 vs 实际」对照展示。
    """

    __tablename__ = "user_study_goals"

    user_key: Mapped[str] = mapped_column(
        String(64), primary_key=True, comment="匿名学习标识"
    )
    daily_new_words: Mapped[int] = mapped_column(
        Integer, nullable=False, default=20, comment="每日计划背诵单词数（0 = 未设置）"
    )
    daily_review_words: Mapped[int] = mapped_column(
        Integer, nullable=False, default=30, comment="每日计划复习单词数（0 = 未设置）"
    )
    daily_drill_questions: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, comment="每日计划练习题数（0 = 未设置）"
    )
    daily_sentences: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, comment="每日计划句子翻译数（0 = 未设置）"
    )

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<UserStudyGoal {self.user_key}>"


class UserVocabularyState(TimestampMixin, Base):
    """用户对单个条目的掌握状态（一人一条目一行）。"""

    __tablename__ = "user_vocabulary_states"
    __table_args__ = (
        UniqueConstraint("user_key", "item_id", name="uq_user_item_state"),
        Index("ix_user_vocab_state_due", "user_key", "status", "due_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_key: Mapped[str] = mapped_column(
        String(64), nullable=False, comment="匿名学习标识"
    )
    item_id: Mapped[int] = mapped_column(
        ForeignKey("vocabulary_items.id", ondelete="CASCADE"),
        nullable=False,
        comment="学习条目",
    )
    status: Mapped[MasteryStatus] = _enum_column(
        MasteryStatus, "mastery_status", nullable=False, default=MasteryStatus.NEW
    )
    step: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, comment="当前间隔档位 0–5"
    )
    interval_days: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, comment="当前档位对应的天数"
    )
    due_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, comment="下次复习时间"
    )
    repetitions: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, comment="累计作答次数"
    )
    correct_count: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, comment="累计答对次数"
    )
    lapse_count: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, comment="累计答错次数"
    )
    consecutive_correct: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, comment="连续答对次数"
    )
    wrong_count: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, comment="进入错词本的错误次数，掌握时清零"
    )
    last_rating: Mapped[Rating | None] = _enum_column(
        Rating, "rating", nullable=True
    )
    last_advanced_on: Mapped[str | None] = mapped_column(
        String(10), nullable=True, comment="最近一次推进档位的当地日期（同日只推进一次）"
    )
    first_seen_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, comment="第一次接触时间"
    )
    last_reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, comment="最近复习时间"
    )
    last_wrong_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, comment="最近答错时间"
    )
    mastered_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, comment="掌握时间"
    )
    mastery_source: Mapped[MasterySource | None] = _enum_column(
        MasterySource, "mastery_source", nullable=True
    )
    interval_override: Mapped[int | None] = mapped_column(
        Integer, nullable=True, comment="可选：人为固定下一次间隔天数"
    )
    relearned: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default="0", comment="是否已重新学习"
    )
    wrong_book_override: Mapped[WrongBookOverride | None] = _enum_column(
        WrongBookOverride, "wrong_book_override", nullable=True
    )
    algorithm_version: Mapped[str] = mapped_column(
        String(32), nullable=False, comment="复习算法版本号"
    )

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<UserVocabularyState {self.user_key}/{self.item_id} {self.status}>"


class VocabularyStudySession(TimestampMixin, Base):
    """一次学习会话。"""

    __tablename__ = "vocabulary_study_sessions"
    __table_args__ = (
        Index("ix_study_sessions_uk_kind", "user_key", "kind", "status", "study_date"),
        Index("ix_study_sessions_uk_created", "user_key", "created_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_key: Mapped[str] = mapped_column(
        String(64), nullable=False, comment="匿名学习标识"
    )
    kind: Mapped[StudySessionKind] = _enum_column(
        StudySessionKind, "study_session_kind", nullable=False
    )
    exercise_type: Mapped[ExerciseType | None] = _enum_column(
        ExerciseType, "exercise_type", nullable=True
    )
    scope: Mapped[dict | None] = mapped_column(
        JSON, nullable=True, comment="筛选条件快照"
    )
    study_date: Mapped[str] = mapped_column(
        String(10), nullable=False, comment="当地日期，用于恢复今天的会话"
    )
    status: Mapped[StudySessionStatus] = _enum_column(
        StudySessionStatus, "study_session_status", nullable=False,
        default=StudySessionStatus.IN_PROGRESS,
    )
    algorithm_version: Mapped[str] = mapped_column(
        String(32), nullable=False, comment="复习算法版本号"
    )
    finished_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, comment="结束时间"
    )

    items: Mapped[list["VocabularyStudySessionItem"]] = relationship(
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="VocabularyStudySessionItem.position",
    )

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<VocabularyStudySession #{self.id} {self.kind} {self.status}>"


class VocabularyStudySessionItem(Base):
    """会话中的一个题面（含快照，保证刷新后选项不变）。"""

    __tablename__ = "vocabulary_study_session_items"
    __table_args__ = (
        UniqueConstraint("session_id", "position", name="uq_session_position"),
        Index("ix_session_items_item", "item_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    session_id: Mapped[int] = mapped_column(
        ForeignKey("vocabulary_study_sessions.id", ondelete="CASCADE"),
        nullable=False,
        comment="所属会话",
    )
    position: Mapped[int] = mapped_column(
        Integer, nullable=False, comment="题目在会话中的顺序"
    )
    item_id: Mapped[int] = mapped_column(
        ForeignKey("vocabulary_items.id", ondelete="CASCADE"),
        nullable=False,
        comment="学习条目",
    )
    exercise_type: Mapped[ExerciseType | None] = _enum_column(
        ExerciseType, "exercise_type", nullable=True
    )
    attempt_no: Mapped[int] = mapped_column(
        Integer, nullable=False, default=1, comment="第几次尝试"
    )
    payload: Mapped[dict | None] = mapped_column(
        JSON, nullable=True, comment="选项和题面快照"
    )
    status: Mapped[StudySessionItemStatus] = _enum_column(
        StudySessionItemStatus, "study_session_item_status", nullable=False,
        default=StudySessionItemStatus.PENDING,
    )
    answered_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, comment="作答时间"
    )

    session: Mapped[VocabularyStudySession] = relationship(back_populates="items")

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<VocabularyStudySessionItem #{self.id} pos={self.position}>"


class VocabularyReviewLog(Base):
    """复习日志（只追加，每次作答一行）。"""

    __tablename__ = "vocabulary_review_logs"
    __table_args__ = (
        UniqueConstraint("user_key", "client_event_id", name="uq_user_event_id"),
        Index("ix_review_logs_uk_created", "user_key", "created_at"),
        Index("ix_review_logs_uk_item_created", "user_key", "item_id", "created_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_key: Mapped[str] = mapped_column(
        String(64), nullable=False, comment="匿名学习标识"
    )
    item_id: Mapped[int] = mapped_column(
        ForeignKey("vocabulary_items.id", ondelete="CASCADE"),
        nullable=False,
        comment="学习条目",
    )
    session_item_id: Mapped[int | None] = mapped_column(
        ForeignKey("vocabulary_study_session_items.id", ondelete="SET NULL"),
        nullable=True,
        comment="会话条目；会话条目删除时置空",
    )
    event_type: Mapped[StudyEventType] = _enum_column(
        StudyEventType, "study_event_type", nullable=False
    )
    exercise_type: Mapped[ExerciseType | None] = _enum_column(
        ExerciseType, "exercise_type", nullable=True
    )
    grading_mode: Mapped[GradingMode | None] = _enum_column(
        GradingMode, "grading_mode", nullable=True
    )
    rating: Mapped[Rating | None] = _enum_column(Rating, "rating", nullable=True)
    is_correct: Mapped[bool | None] = mapped_column(
        Boolean, nullable=True, comment="答题结果"
    )
    user_answer: Mapped[str | None] = mapped_column(
        String(500), nullable=True, comment="用户输入"
    )
    response_ms: Mapped[int | None] = mapped_column(
        Integer, nullable=True, comment="作答耗时（毫秒）"
    )
    step_before: Mapped[int | None] = mapped_column(
        Integer, nullable=True, comment="作答前档位"
    )
    step_after: Mapped[int | None] = mapped_column(
        Integer, nullable=True, comment="作答后档位"
    )
    algorithm_version: Mapped[str] = mapped_column(
        String(32), nullable=False, comment="复习算法版本号"
    )
    client_event_id: Mapped[str] = mapped_column(
        String(64), nullable=False, comment="前端生成的幂等键"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, comment="练习时间"
    )

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<VocabularyReviewLog #{self.id} {self.event_type}>"
