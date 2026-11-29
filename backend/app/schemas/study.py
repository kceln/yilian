"""学习与复习接口的数据结构（需要 X-Client-Id）。

进度、档位、下次复习时间一律以服务端返回为准；前端只展示，不自己算日期。
时间对外统一输出带时区（+00:00），并附带当地日期字符串 `due_date`。
"""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field, computed_field

from app.core.taxonomy import MASTERY_STATUS_LABELS, RATING_LABELS
from app.models.practice import ExamType
from app.models.study import (
    MasteryStatus,
    Rating,
    StudySessionKind,
    StudySessionStatus,
)


class StudyOverviewCounts(BaseModel):
    """学习中心首页五个数字（全部来自真实查询，无数据则为 0）。"""

    word_count: int = 0
    phrase_count: int = 0
    new_due_today: int = 0
    review_due_today: int = 0
    mastered_count: int = 0
    wrong_today: int = 0
    weakness_count: int = 0
    recommend_strengthen: int = 0


class StudyOverview(BaseModel):
    """学习中心首页聚合。"""

    counts: StudyOverviewCounts
    today: str
    timezone: str
    daily_new_target: int = 20


class StudySettingsIn(BaseModel):
    """更新学习设置。"""

    target_exam_type: ExamType | None = None
    daily_new_limit: int | None = Field(default=None, ge=1, le=100)
    daily_review_limit: int | None = Field(default=None, ge=0, le=500)


class StudySettingsOut(BaseModel):
    """当前学习设置。"""

    target_exam_type: ExamType
    daily_new_limit: int
    daily_review_limit: int


class ReciteScope(BaseModel):
    """背诵会话的学习范围。"""

    exam_type: ExamType | None = None
    topic: str | None = None
    item_type: str | None = None


class SessionStartIn(BaseModel):
    """开始（或恢复）一次背诵会话。"""

    kind: StudySessionKind = StudySessionKind.RECITE
    scope: ReciteScope | None = None
    count: int = Field(default=20, ge=1, le=100, description="本次学习词数")


class RecitePrompt(BaseModel):
    """背诵卡片题面（默认不透露释义）。"""

    session_item_id: int
    position: int
    item_id: int
    item_type: str
    display_text: str
    phonetic_br: str | None = None
    phonetic_us: str | None = None
    senses: list = Field(default_factory=list)
    example: dict | None = None
    collocations: list = Field(default_factory=list)
    exam_types: list[str] = Field(default_factory=list)
    topics: list[str] = Field(default_factory=list)


class SessionSummary(BaseModel):
    """会话进度汇总。"""

    id: int
    kind: StudySessionKind
    status: StudySessionStatus
    total: int
    answered: int
    correct: int


class SessionStartOut(BaseModel):
    """开始 / 恢复会话的返回：摘要 + 当前题 + 今日概况。"""

    session: SessionSummary
    current: RecitePrompt | None = None
    today_new_learned: int = 0
    today_new_target: int = 20
    remaining: int = 0
    resumed: bool = False


class AnswerIn(BaseModel):
    """提交一题的评分。"""

    session_item_id: int
    client_event_id: str = Field(min_length=8, max_length=64)
    rating: Rating
    response_ms: int | None = Field(default=None, ge=0)


class ItemStateOut(BaseModel):
    """作答后该词的状态。"""

    status: MasteryStatus
    step: int
    interval_days: int
    due_at: datetime | None = None
    due_date: str | None = None
    lapse_count: int
    consecutive_correct: int

    @computed_field  # type: ignore[prop-decorator]
    @property
    def status_label(self) -> str:
        return MASTERY_STATUS_LABELS[self.status]


class SessionProgress(BaseModel):
    """作答后的会话进度。"""

    answered: int
    total: int
    correct: int


class AnswerOut(BaseModel):
    """提交一题后的返回。"""

    rating: Rating
    is_correct: bool
    item_state: ItemStateOut
    progress: SessionProgress
    finished: bool
    next: RecitePrompt | None = None
    result: "SessionResultOut | None" = None

    @computed_field  # type: ignore[prop-decorator]
    @property
    def rating_label(self) -> str:
        return RATING_LABELS[self.rating]


class SessionResultOut(BaseModel):
    """本组结果统计。"""

    total: int
    known: int
    fuzzy: int
    forgot: int
    mastered_new: int = 0
    study_date: str


class SessionListItem(BaseModel):
    """历史会话条目。"""

    id: int
    kind: StudySessionKind
    status: StudySessionStatus
    study_date: str
    total: int = 0
    answered: int = 0
    correct: int = 0
    finished_at: datetime | None = None
    created_at: datetime


class WrongBookItem(BaseModel):
    """错词本条目。"""

    item_id: int
    display_text: str
    item_type: str
    status: MasteryStatus
    step: int
    wrong_count: int
    last_wrong_at: datetime | None = None
    due_at: datetime | None = None

    @computed_field  # type: ignore[prop-decorator]
    @property
    def status_label(self) -> str:
        return MASTERY_STATUS_LABELS[self.status]


class VocabularyListBucket(BaseModel):
    """待复习 / 已掌握 / 模糊等列表的统一条目。"""

    item_id: int
    display_text: str
    item_type: str
    status: MasteryStatus
    step: int
    due_at: datetime | None = None
    due_date: str | None = None
    wrong_count: int = 0
    last_reviewed_at: datetime | None = None

    @computed_field  # type: ignore[prop-decorator]
    @property
    def status_label(self) -> str:
        return MASTERY_STATUS_LABELS[self.status]


class WrongBookDetailItem(BaseModel):
    """错词强化中心条目（含释义、主题、考试级别、掌握状态、下次复习时间）。"""

    item_id: int
    display_text: str
    meaning: str
    item_type: str
    status: MasteryStatus
    step: int
    wrong_count: int
    last_wrong_at: datetime | None = None
    due_at: datetime | None = None
    due_date: str | None = None
    topics: list[str] = Field(default_factory=list)
    exam_types: list[str] = Field(default_factory=list)

    @computed_field  # type: ignore[prop-decorator]
    @property
    def status_label(self) -> str:
        return MASTERY_STATUS_LABELS[self.status]


class WrongBookStats(BaseModel):
    """错词本统计。"""

    total: int = 0
    today_new: int = 0
    to_remaster: int = 0
    remastered: int = 0


class WrongBookCenter(BaseModel):
    """错词强化中心聚合：统计 + 筛选后的条目列表。"""

    stats: WrongBookStats
    items: list[WrongBookDetailItem] = Field(default_factory=list)
    total: int = 0


class WeaknessItemOut(BaseModel):
    """薄弱词汇条目。"""

    item_id: int
    display_text: str
    meaning: str
    item_type: str
    status: str
    step: int
    score: int
    drill_wrong: int = 0
    recite_forgot: int = 0
    recite_fuzzy: int = 0
    recent_lapse: int = 0
    due_at: datetime | None = None
