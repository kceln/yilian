"""真题专项练习的 API 数据结构（第十六阶段）。

与单题自由练习（practice.py 的 QuestionDetail / AttemptOut）分离：
本模块表达「一次组卷多题、整套连续练习」的会话语义。

约定与全站一致：
- 中文展示名由 taxonomy 统一提供；
- 参考译文是否下发由服务层唯一裁决（`resolve_reference`），Schema 只携带结果与说明；
- 不做 AI 批改 / 评分 / 生成译文，只做「逐题翻译 + 用户自评」。
"""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from app.models.practice_session import (
    PracticeSelfRating,
    PracticeSessionItemStatus,
    PracticeSessionStatus,
)


class PracticeSessionStartIn(BaseModel):
    """开始专项练习（组卷）。"""

    exam_type: str | None = Field(default=None, description="cet4 / cet6，null 不限")
    source_type: str = Field(default="past_exam", description="past_exam / mock")
    topic: str | None = Field(default=None, description="主题代码")
    exam_year: int | None = Field(default=None, ge=2000, le=2100, description="真题年份")
    exam_session: str | None = Field(default=None, description="考试批次，如 2022年6月")
    mode: str = Field(default="sequential", description="random / sequential")
    count: int = Field(default=10, ge=1, le=50, description="题量")
    seed: int | None = Field(default=None, description="随机种子（测试可复现）")
    question_ids: list[int] | None = Field(default=None, description="重练指定题目 id")


class PracticeSessionItemOut(BaseModel):
    """一题题面（含作答状态；参考译文仅在提交后下发）。"""

    session_item_id: int
    position: int
    question_id: int
    title: str
    exam_type: str
    source_type: str
    exam_year: int | None = None
    exam_session: str | None = None
    topic: str
    chinese_text: str
    source_name: str
    draft: str = ""
    status: str = "draft"
    self_rating: str | None = None
    submitted: bool = False
    reference_translation: str | None = Field(default=None, description="仅提交后且授权时下发")
    reference_available: bool = False
    reference_notice: str | None = None


class PracticeSessionOut(BaseModel):
    """会话详情。"""

    session_id: int
    exam_type: str | None = None
    source_type: str
    topic: str | None = None
    scope: dict | None = None
    mode: str
    total: int
    status: str
    answered: int
    items: list[PracticeSessionItemOut] = Field(default_factory=list)


class PracticeDraftIn(BaseModel):
    """保存草稿。"""

    session_item_id: int
    translation: str = Field(default="", max_length=20000)


class PracticeSubmitIn(BaseModel):
    """提交一题：译文 + 自评。"""

    session_item_id: int
    translation: str | None = Field(default=None, max_length=20000)
    self_rating: PracticeSelfRating = Field(description="掌握 / 基本理解 / 需要复习")


class PracticeSubmitOut(BaseModel):
    """提交结果。"""

    session_item_id: int
    status: PracticeSessionItemStatus
    self_rating: PracticeSelfRating | None = None
    submitted_at: datetime | None = None


class PracticeResultEntry(BaseModel):
    """结果页的一题：用户译文 + 参考译文 + 自评。"""

    session_item_id: int
    position: int
    question_id: int
    title: str
    chinese_text: str
    reference_translation: str | None = None
    reference_available: bool = False
    reference_notice: str | None = None
    user_translation: str
    self_rating: str | None = None
    status: str
    exam_type: str
    source_type: str
    exam_year: int | None = None
    exam_session: str | None = None
    topic: str
    source_name: str


class PracticeResultOut(BaseModel):
    """会话结果。"""

    session_id: int
    exam_type: str | None = None
    source_type: str
    status: str
    total: int
    answered: int
    entries: list[PracticeResultEntry] = Field(default_factory=list)


class PracticeSessionListItem(BaseModel):
    """历史记录列表条目。"""

    session_id: int
    exam_type: str | None = None
    source_type: str
    topic: str | None = None
    scope: dict | None = None
    mode: str
    total: int
    answered: int
    status: str
    created_at: datetime
    finished_at: datetime | None = None
    question_ids: list[int] = Field(
        default_factory=list, description="本会话包含的题目 id（按顺序，供精确重练）"
    )


class PracticeStatsOut(BaseModel):
    """真题练习统计（学习中心联动，全部来自真实记录）。"""

    total_submitted: int = 0
    today_submitted: int = 0
    cet4_submitted: int = 0
    cet6_submitted: int = 0
    completed_sessions: int = 0
    unpublished_past_exam: int = 0
    recent_sessions: list[dict] = Field(default_factory=list)
