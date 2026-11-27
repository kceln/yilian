"""题库与练习的 API 数据结构。

与学习中心保持同一套约定：ORM 对象不直接出参，中文名由 taxonomy 统一提供。
**参考译文是否下发由服务层决定**，Schema 只负责携带结果与说明，
这样「有没有授权」这件事只有一个判断入口，不会在多个接口里各写一套。
"""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, computed_field

from app.core.taxonomy import (
    ATTEMPT_STATUS_LABELS,
    AUTHORIZATION_LABELS,
    EXAM_TYPE_LABELS,
    QUESTION_DIFFICULTY_LABELS,
    QUESTION_SOURCE_LABELS,
    TOPIC_LABELS,
    VERIFICATION_LABELS,
)
from app.models.practice import (
    AttemptStatus,
    AuthorizationStatus,
    ExamType,
    QuestionDifficulty,
    QuestionSourceType,
    QuestionTopic,
    VerificationStatus,
)
from app.schemas.article import TaxonomyOption


class PracticeOption(TaxonomyOption):
    """筛选选项，附带当前可见题目数量，避免前端自己算。"""

    count: int = 0


class PracticeTaxonomy(BaseModel):
    """题目列表筛选栏所需字典。"""

    exam_types: list[PracticeOption]
    source_types: list[PracticeOption]
    topics: list[PracticeOption]
    difficulties: list[PracticeOption]
    years: list[int] = Field(default_factory=list, description="真实且已核验的真题年份")


class QuestionListItem(BaseModel):
    """列表卡片所需的题目信息。"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    title: str
    exam_type: ExamType
    source_type: QuestionSourceType
    exam_year: int | None = None
    exam_session: str | None = None
    topic: QuestionTopic
    difficulty: QuestionDifficulty
    chinese_text: str
    source_name: str
    verification_status: VerificationStatus
    authorization_status: AuthorizationStatus
    created_at: datetime

    @computed_field  # type: ignore[prop-decorator]
    @property
    def exam_type_label(self) -> str:
        return EXAM_TYPE_LABELS[self.exam_type]

    @computed_field  # type: ignore[prop-decorator]
    @property
    def source_type_label(self) -> str:
        return QUESTION_SOURCE_LABELS[self.source_type]

    @computed_field  # type: ignore[prop-decorator]
    @property
    def topic_label(self) -> str:
        return TOPIC_LABELS[self.topic]

    @computed_field  # type: ignore[prop-decorator]
    @property
    def difficulty_label(self) -> str:
        return QUESTION_DIFFICULTY_LABELS[self.difficulty]

    @computed_field  # type: ignore[prop-decorator]
    @property
    def verification_label(self) -> str:
        return VERIFICATION_LABELS[self.verification_status]

    @computed_field  # type: ignore[prop-decorator]
    @property
    def authorization_label(self) -> str:
        return AUTHORIZATION_LABELS[self.authorization_status]

    @computed_field  # type: ignore[prop-decorator]
    @property
    def char_count(self) -> int:
        """中文字符数（不计空白），用于展示题量与估算耗时。"""
        return len(''.join(self.chinese_text.split()))

    @computed_field  # type: ignore[prop-decorator]
    @property
    def chinese_preview(self) -> str:
        # 中文原文在内容文件里按行折行书写，展示时要合并成一段，不能留空格
        text = ''.join(self.chinese_text.split())
        return text if len(text) <= 80 else f"{text[:80]}…"


class AttemptOut(BaseModel):
    """一条练习记录（不含题目信息）。"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    question_id: int
    status: AttemptStatus
    answer_text: str
    started_at: datetime
    submitted_at: datetime | None = None
    created_at: datetime
    updated_at: datetime

    @computed_field  # type: ignore[prop-decorator]
    @property
    def status_label(self) -> str:
        return ATTEMPT_STATUS_LABELS[self.status]

    @computed_field  # type: ignore[prop-decorator]
    @property
    def answer_char_count(self) -> int:
        """译文有效字符数（不计空白）。英文词数由前端按空格切分单独统计。"""
        return len(''.join(self.answer_text.split()))


class AttemptListItem(AttemptOut):
    """练习记录列表：把题目摘要一起带上，避免前端逐条再查。"""

    question_slug: str
    question_title: str
    exam_type: ExamType
    source_type: QuestionSourceType
    topic: QuestionTopic

    @computed_field  # type: ignore[prop-decorator]
    @property
    def exam_type_label(self) -> str:
        return EXAM_TYPE_LABELS[self.exam_type]

    @computed_field  # type: ignore[prop-decorator]
    @property
    def source_type_label(self) -> str:
        return QUESTION_SOURCE_LABELS[self.source_type]

    @computed_field  # type: ignore[prop-decorator]
    @property
    def topic_label(self) -> str:
        return TOPIC_LABELS[self.topic]


class QuestionDetail(QuestionListItem):
    """题目详情：原文 + 参考译文（受授权控制）+ 我的草稿。"""

    source_url: str | None = None
    source_description: str
    verification_note: str | None = None
    authorization_note: str | None = None

    reference_translation: str | None = Field(
        default=None, description="仅在有展示授权时下发，否则为 null"
    )
    reference_available: bool = Field(
        default=False, description="是否已获授权展示参考译文"
    )
    reference_notice: str | None = Field(
        default=None, description="参考译文不可展示时的说明"
    )

    active_attempt: AttemptOut | None = Field(
        default=None, description="当前未提交的草稿，没有则为 null"
    )
    my_attempt_count: int = Field(default=0, description="我对该题的练习次数")


class AttemptDetail(BaseModel):
    """单条练习记录详情：含题目信息与参考译文（同样受授权控制）。"""

    attempt: AttemptOut
    question: QuestionListItem
    chinese_text: str
    source_description: str
    reference_translation: str | None = None
    reference_available: bool = False
    reference_notice: str | None = None


class OverviewCounts(BaseModel):
    """题库首页数字，全部来自真实查询。"""

    total_questions: int = 0
    past_exam: int = 0
    past_exam_cet4: int = 0
    past_exam_cet6: int = 0
    mock: int = 0
    textbook_exercise: int = 0
    pending_verification: int = 0
    internal_only: int = 0
    attempts_total: int = 0
    attempts_submitted: int = 0


class PracticeOverview(BaseModel):
    """题库首页聚合数据。"""

    counts: OverviewCounts
    recent_attempts: list[AttemptListItem] = Field(default_factory=list)
    recommended: list[QuestionListItem] = Field(default_factory=list)


class AttemptCreate(BaseModel):
    """开始练习：为某道题创建（或复用）一个草稿。"""

    question_slug: str = Field(min_length=1, max_length=120, description="题目 slug")
    answer_text: str = Field(default='', max_length=20000, description="初始译文，可为空")


class AttemptUpdate(BaseModel):
    """保存草稿。"""

    answer_text: str = Field(default='', max_length=20000)


class AttemptSubmit(BaseModel):
    """提交练习；可同时带上最后一次编辑的内容，避免漏存。"""

    answer_text: str | None = Field(default=None, max_length=20000)


# ============================================================
# 私人材料
# ============================================================


class PrivateMaterialNotice(BaseModel):
    """私人材料的使用范围声明。

    文案放在后端而不是前端，是因为这段说明同时承担「告知」与「免责」两个作用：
    它得和数据库里的 authorization_status / verification_status 说同一件事。
    如果让每个页面各写一份，迟早会出现某个页面漏写、或者写得比实际授权更宽松。
    """

    heading: str
    paragraphs: list[str]


class PrivateQuestionList(BaseModel):
    """私人材料列表：说明 + 条目。"""

    notice: PrivateMaterialNotice
    total: int
    items: list[QuestionListItem] = Field(default_factory=list)


class PrivateQuestionDetail(BaseModel):
    """私人材料详情：说明 + 题目（参考译文同样受授权控制）。"""

    notice: PrivateMaterialNotice
    question: QuestionDetail
