"""句子级翻译练习的 API 数据结构。

约定与全站一致：中文展示名由 taxonomy 统一提供；参考译文即句子本身对应的
另一语言原文（人工审核的中英对照句），不做 AI 生成、不做自动判分。
"""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from app.models.sentence import (
    SentenceDirection,
    SentenceSelfRating,
    SentenceSessionStatus,
    SentenceSubmissionStatus,
)


class SentenceVocabHint(BaseModel):
    """一句的重点词汇提示（来自已发布词汇）。"""

    item_id: int
    text: str
    meaning: str = ""
    part_of_speech: str | None = None
    item_type: str = "word"


class SentencePracticeStartIn(BaseModel):
    """开始句子练习。"""

    direction: SentenceDirection = Field(description="翻译方向")
    exam_type: str | None = Field(default=None, description="cet4 / cet6")
    topic: str | None = Field(default=None, description="词汇主题代码")
    source_type: str | None = Field(default=None, description="文章来源类型代码")
    mode: str = Field(default="random", description="random / sequential")
    count: int = Field(default=10, ge=1, le=50, description="题量")
    seed: int | None = Field(default=None, description="随机种子（测试可复现）")
    sentence_ids: list[int] | None = Field(default=None, description="重练指定句子 id")


class SentenceItemOut(BaseModel):
    """一句题面（提交后才下发参考译文）。"""

    session_item_id: int
    position: int
    sentence_id: int
    prompt: str
    vocab_hints: list[SentenceVocabHint] = Field(default_factory=list)
    draft: str = ""
    status: str = "draft"
    self_rating: str | None = None
    submitted: bool = False
    reference_translation: str | None = Field(
        default=None, description="参考译文，仅在提交后下发"
    )


class SentenceSessionOut(BaseModel):
    """会话详情。"""

    session_id: int
    direction: str
    mode: str
    scope: dict | None = None
    total: int
    status: str
    answered: int
    items: list[SentenceItemOut] = Field(default_factory=list)


class SentenceDraftIn(BaseModel):
    """保存草稿。"""

    session_item_id: int
    translation: str = Field(default="", max_length=10000)


class SentenceSubmitIn(BaseModel):
    """提交一句：译文 + 自评。"""

    session_item_id: int
    translation: str | None = Field(default=None, max_length=10000)
    self_rating: SentenceSelfRating = Field(description="掌握 / 基本理解 / 需要复习")


class SentenceSubmissionOut(BaseModel):
    """提交结果。"""

    session_item_id: int
    status: SentenceSubmissionStatus
    self_rating: SentenceSelfRating | None = None
    submitted_at: datetime | None = None


class SentenceResultEntry(BaseModel):
    """结果页的一句：用户译文 + 参考译文 + 重点词汇 + 自评。"""

    session_item_id: int
    position: int
    sentence_id: int
    english_text: str
    chinese_text: str
    reference_translation: str
    user_translation: str
    self_rating: str | None = None
    status: str
    vocab_hints: list[SentenceVocabHint] = Field(default_factory=list)
    explanation: str | None = None
    article_title: str
    source_label: str


class SentenceResultOut(BaseModel):
    """会话结果。"""

    session_id: int
    direction: str
    status: str
    total: int
    answered: int
    entries: list[SentenceResultEntry] = Field(default_factory=list)


class SentenceSessionListItem(BaseModel):
    """历史记录列表条目。"""

    session_id: int
    direction: str
    status: str
    mode: str
    scope: dict | None = None
    total: int
    answered: int
    created_at: datetime
    finished_at: datetime | None = None
    sentence_ids: list[int] = Field(
        default_factory=list, description="本会话包含的句子 id（按题目顺序，供精确重练）"
    )


class SentenceStatsOut(BaseModel):
    """学习中心句子练习统计。"""

    total_submitted: int = 0
    today_submitted: int = 0
    need_review: int = 0
    recent_sessions: list[dict] = Field(default_factory=list)
