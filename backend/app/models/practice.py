"""题库与练习模型：翻译题目 / 练习记录。

设计要点
--------
1. **来源与授权是两个独立维度**。`source_type` 说明题目是哪来的，
   `verification_status` 说明出处是否核实过，`authorization_status` 说明有没有
   权利展示原文、`reference_translation_authorized` 说明有没有权利展示参考译文。
   四者互不推导：有参考译文不等于真题，是真题不等于已授权。
2. 真题必须能落实到「哪一年、哪个批次、哪份来源」，因此 `exam_year` /
   `exam_session` / `source_name` 在 `source_type=past_exam` 时由写入期校验强制要求，
   但普通模拟题不得填写年份，避免把原创题伪装成真题。
3. 练习记录**只追加不覆盖**。每次练习都是新的一行；草稿可以反复更新，
   提交后即冻结，再次练习会创建新记录，因此历史提交永远不会被冲掉。
4. 当前没有账号体系，用浏览器端生成并持久化的 `user_key` 作为匿名练习标识。
   它是「同一浏览器的稳定标识」，不是身份认证，也不能跨设备同步。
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
    Text,
    func,
)
from sqlalchemy import Enum as SqlEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.base import TimestampMixin


class ExamType(str, Enum):
    """考试类型。"""

    CET4 = "cet4"
    CET6 = "cet6"


class QuestionSourceType(str, Enum):
    """题目来源。

    past_exam 只允许用于可核实出处、可核实年份的真实考题；
    平台自己编写的题目一律用 mock；教材课后练习用 textbook_exercise。
    """

    PAST_EXAM = "past_exam"
    MOCK = "mock"
    TEXTBOOK_EXERCISE = "textbook_exercise"


class QuestionTopic(str, Enum):
    """题目主题，与教材《中国文化概况》的章节体系对齐。"""

    PHILOSOPHY_RELIGION = "philosophy_religion"
    LITERATURE = "literature"
    ART = "art"
    EDUCATION = "education"
    SCIENCE_TECHNOLOGY = "science_technology"
    SPORTS = "sports"
    TRADITIONAL_FESTIVALS = "traditional_festivals"
    FOOD_CULTURE = "food_culture"
    CLOTHING = "clothing"
    ARCHITECTURE = "architecture"
    TOURISM_CITIES = "tourism_cities"
    WORLD_HERITAGE = "world_heritage"
    # 四六级翻译常考经济社会发展类话题，教材章节体系里没有对应章节，
    # 单列一项，避免把「民营经济」硬塞进「科技」或「教育」。
    ECONOMY_SOCIETY = "economy_society"


class QuestionDifficulty(str, Enum):
    """题目难度。

    取值与文章难度一致，但单独定义，避免「文章难度」与「题目难度」
    将来各自演化时互相牵制。
    """

    CET4_BASIC = "cet4_basic"
    CET4_ADVANCED = "cet4_advanced"
    CET6_ADVANCED = "cet6_advanced"


class VerificationStatus(str, Enum):
    """出处核验状态。"""

    PENDING = "pending"
    VERIFIED = "verified"
    REJECTED = "rejected"


class AuthorizationStatus(str, Enum):
    """版权授权状态（针对题目原文）。

    与核验状态完全独立：来源核实清楚，不代表有权公开原文。
    """

    PENDING = "pending"
    AUTHORIZED = "authorized"
    UNAUTHORIZED = "unauthorized"
    INTERNAL_ONLY = "internal_only"


class AttemptStatus(str, Enum):
    """练习记录状态。"""

    DRAFT = "draft"
    SUBMITTED = "submitted"


class GradingStatus(str, Enum):
    """一次批改的执行状态。

    succeeded 之外的任何状态都不允许当作「有效得分」展示，
    避免把失败 / 进行中包装成一次成功的批改。
    """

    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


def _enum_column(enum_cls: type[Enum], name: str, *, default=None):
    """枚举列：统一存 VARCHAR，不用数据库原生 ENUM（与文章模型保持一致）。"""
    return mapped_column(
        SqlEnum(
            enum_cls,
            native_enum=False,
            length=32,
            validate_strings=True,
            values_callable=lambda items: [item.value for item in items],
            name=name,
        ),
        nullable=False,
        default=default,
    )


class TranslationQuestion(TimestampMixin, Base):
    """一道整段翻译题目。"""

    __tablename__ = "translation_questions"
    __table_args__ = (
        # 列表页的三种高频组合
        Index("ix_translation_questions_public", "is_published", "source_type", "exam_type"),
        Index("ix_translation_questions_public_year", "is_published", "exam_year"),
        Index("ix_translation_questions_public_topic", "is_published", "topic"),
        Index("ix_translation_questions_public_created", "is_published", "created_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    slug: Mapped[str] = mapped_column(
        String(120), unique=True, index=True, nullable=False, comment="题目唯一标识"
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False, comment="题目名称")
    exam_type: Mapped[ExamType] = _enum_column(ExamType, "exam_type")

    source_type: Mapped[QuestionSourceType] = _enum_column(
        QuestionSourceType, "question_source_type"
    )
    exam_year: Mapped[int | None] = mapped_column(
        Integer, nullable=True, index=True, comment="真题年份，非真题必须为空"
    )
    exam_session: Mapped[str | None] = mapped_column(
        String(32), nullable=True, comment="考试批次，如 2021年6月"
    )
    topic: Mapped[QuestionTopic] = _enum_column(QuestionTopic, "question_topic")
    difficulty: Mapped[QuestionDifficulty] = _enum_column(
        QuestionDifficulty, "question_difficulty"
    )

    chinese_text: Mapped[str] = mapped_column(Text, nullable=False, comment="中文原文")
    reference_translation: Mapped[str | None] = mapped_column(
        Text, nullable=True, comment="参考译文，可为空"
    )
    reference_translation_authorized: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default="0",
        comment="参考译文是否获授权展示，与原文授权相互独立",
    )

    source_name: Mapped[str] = mapped_column(
        String(200), nullable=False, comment="来源名称"
    )
    source_url: Mapped[str | None] = mapped_column(
        String(500), nullable=True, comment="来源网址"
    )
    source_description: Mapped[str] = mapped_column(
        Text, nullable=False, comment="来源说明 / 与真题的关系"
    )

    verification_status: Mapped[VerificationStatus] = _enum_column(
        VerificationStatus, "question_verification_status"
    )
    verification_note: Mapped[str | None] = mapped_column(
        Text, nullable=True, comment="核验依据：依据哪份材料、比对了什么"
    )
    authorization_status: Mapped[AuthorizationStatus] = _enum_column(
        AuthorizationStatus, "question_authorization_status"
    )
    authorization_note: Mapped[str | None] = mapped_column(
        Text, nullable=True, comment="授权说明：授权方、范围或仅内部使用的原因"
    )

    is_published: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default="0",
        index=True,
        comment="是否对外展示",
    )

    attempts: Mapped[list["TranslationAttempt"]] = relationship(
        back_populates="question",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<TranslationQuestion {self.slug}>"


class TranslationAttempt(TimestampMixin, Base):
    """一次练习记录。

    同一题可以有多条记录；草稿可更新，提交后只读。
    """

    __tablename__ = "translation_attempts"
    __table_args__ = (
        Index("ix_translation_attempts_user_status", "user_key", "status"),
        Index("ix_translation_attempts_user_question", "user_key", "question_id"),
        Index("ix_translation_attempts_user_created", "user_key", "created_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_key: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
        index=True,
        comment="匿名练习标识（浏览器端生成），不是登录账号",
    )
    question_id: Mapped[int] = mapped_column(
        ForeignKey("translation_questions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="所属题目",
    )
    answer_text: Mapped[str] = mapped_column(
        Text, nullable=False, default="", server_default="", comment="用户译文"
    )
    status: Mapped[AttemptStatus] = _enum_column(
        AttemptStatus, "attempt_status", default=AttemptStatus.DRAFT
    )
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        comment="开始作答时间",
    )
    submitted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, comment="提交时间，草稿为空"
    )

    question: Mapped[TranslationQuestion] = relationship(back_populates="attempts")
    gradings: Mapped[list["TranslationGrading"]] = relationship(
        back_populates="attempt",
        cascade="all, delete-orphan",
        order_by="TranslationGrading.id.desc()",
    )

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<TranslationAttempt {self.id} {self.status}>"


class TranslationGrading(TimestampMixin, Base):
    """一次 AI 批改记录。

    设计约束
    --------
    1. **只追加，不覆盖**。同一份答案可以反复批改，每次都是新的一行，
       历史结果永远保留，便于对比「同一答案两次批改是否稳定」。
    2. **不修改原始答案**。`answer_snapshot` 保存批改时看到的译文副本，
       批改流程只读 `attempt`，从不回写。这样即使将来允许用户编辑答案，
       历史批改依然对应它当时评的那段文字。
    3. **失败要留痕**。`grading_status=failed` 时 `error_message` 必填，
       并且 `total_score` 必须为空——失败不能产出一个看起来像成绩的数字。
    4. **可追溯**。`model_provider` / `model_name` / `prompt_version` 三者
       连同 `is_mock` 一起落库，任何时候都能回答「这条结论是谁、用什么
       提示词、在什么模型上给出的」。
    5. **分项不是官方细则**。`vocabulary_feedback` 等分项为平台辅助诊断，
       不映射任何官方评分细则。数据库里不存「官方分项分」，只存总分与档次。
    """

    __tablename__ = "translation_gradings"
    __table_args__ = (
        Index("ix_translation_gradings_attempt", "attempt_id", "created_at"),
        Index("ix_translation_gradings_status", "grading_status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    attempt_id: Mapped[int] = mapped_column(
        ForeignKey("translation_attempts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="所属练习记录",
    )

    # ---------- 可追溯信息 ----------
    model_provider: Mapped[str] = mapped_column(
        String(32), nullable=False, comment="模型供应商，如 deepseek / mock"
    )
    model_name: Mapped[str] = mapped_column(
        String(64), nullable=False, comment="模型名称，如 deepseek-chat"
    )
    prompt_version: Mapped[str] = mapped_column(
        String(32), nullable=False, comment="提示词版本号，改提示词必须同步升版本"
    )
    is_mock: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default="0",
        comment="true 表示结果来自 mock provider，只能用于测试，不得当作真实批改",
    )

    # ---------- 评分 ----------
    total_score: Mapped[int | None] = mapped_column(
        Integer, nullable=True, comment="总分，15 分制；批改失败时为空"
    )
    max_score: Mapped[int] = mapped_column(
        Integer, nullable=False, default=15, server_default="15", comment="满分，固定 15"
    )
    score_band: Mapped[str | None] = mapped_column(
        String(32), nullable=True, comment="评分档次，由后端按总分推导，不取模型自报"
    )
    overall_comment: Mapped[str | None] = mapped_column(
        Text, nullable=True, comment="整体评价"
    )

    # ---------- 诊断明细（JSON） ----------
    strengths: Mapped[list | None] = mapped_column(
        JSON, nullable=True, comment="本次做得好的地方"
    )
    major_issues: Mapped[list | None] = mapped_column(
        JSON, nullable=True, comment="主要问题列表"
    )
    sentence_feedback: Mapped[list | None] = mapped_column(
        JSON, nullable=True, comment="逐句诊断：原文 / 用户译文 / 问题类型 / 原因 / 建议"
    )
    corrected_translation: Mapped[str | None] = mapped_column(
        Text, nullable=True, comment="AI 建议译文；不是官方答案，前端必须标注"
    )
    alternative_expressions: Mapped[list | None] = mapped_column(
        JSON, nullable=True, comment="可替换的表达方式"
    )
    vocabulary_feedback: Mapped[dict | None] = mapped_column(
        JSON, nullable=True, comment="词汇与搭配诊断（辅助诊断，非官方分项）"
    )
    grammar_feedback: Mapped[dict | None] = mapped_column(
        JSON, nullable=True, comment="语法诊断（辅助诊断，非官方分项）"
    )
    coherence_feedback: Mapped[dict | None] = mapped_column(
        JSON, nullable=True, comment="连贯性诊断（辅助诊断，非官方分项）"
    )
    improvement_suggestions: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True,
        comment="提分建议：top_issues / vocabulary / sentence_patterns / recurring_mistakes / next_time_tips",
    )

    # ---------- 状态 ----------
    grading_status: Mapped[GradingStatus] = _enum_column(
        GradingStatus, "translation_grading_status", default=GradingStatus.RUNNING
    )
    error_message: Mapped[str | None] = mapped_column(
        Text, nullable=True, comment="失败原因；成功时为空"
    )

    # ---------- 审计 ----------
    answer_snapshot: Mapped[str] = mapped_column(
        Text, nullable=False, default="", server_default="", comment="批改时看到的译文副本"
    )

    attempt: Mapped[TranslationAttempt] = relationship(back_populates="gradings")

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<TranslationGrading {self.id} {self.grading_status}>"
