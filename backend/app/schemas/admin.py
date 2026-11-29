"""内容管理后台的数据结构。

管理侧能看到**所有**状态的词汇（草稿 / 待审核 / 已审核 / 已发布 / 已下架 / 未通过），
与公开侧的「只下发已审核 + 已发布」完全分开。所有写操作都走管理员认证。
"""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from app.core.taxonomy import (
    CONTENT_REVIEW_STATUS_LABELS,
    EXAM_TYPE_LABELS,
    PART_OF_SPEECH_LABELS,
    PHRASE_TYPE_LABELS,
    VOCABULARY_DIFFICULTY_LABELS,
    VOCABULARY_ITEM_TYPE_LABELS,
    VOCABULARY_TOPIC_LABELS,
)
from app.models.practice import ExamType
from app.models.vocabulary import (
    ContentReviewStatus,
    PartOfSpeech,
    PhraseType,
    VocabularyDifficulty,
    VocabularyItemType,
    VocabularyTopic,
)


class AdminVocabularySense(BaseModel):
    """管理侧的一条释义（含 id，便于编辑）。"""

    id: int | None = None
    part_of_speech: PartOfSpeech | None = None
    meaning_cn: str
    usage_note: str | None = None


class AdminVocabularyExample(BaseModel):
    """管理侧例句。"""

    id: int | None = None
    english_text: str
    chinese_text: str
    target_text: str = ""
    target_start: int = 0
    target_end: int = 0


class AdminVocabularyListItem(BaseModel):
    """管理列表行。"""

    id: int
    item_type: VocabularyItemType
    display_text: str
    difficulty: VocabularyDifficulty
    review_status: ContentReviewStatus
    is_published: bool
    created_via: str
    topics: list[VocabularyTopic] = Field(default_factory=list)
    exam_types: list[ExamType] = Field(default_factory=list)
    sense_count: int = 0
    example_count: int = 0
    reviewed_at: datetime | None = None
    published_at: datetime | None = None
    unpublished_at: datetime | None = None

    @property
    def review_status_label(self) -> str:
        return CONTENT_REVIEW_STATUS_LABELS.get(self.review_status, self.review_status.value)


class AdminVocabularyDetail(AdminVocabularyListItem):
    """管理侧详情：含完整释义、例句、搭配、来源。"""

    phonetic_br: str | None = None
    phonetic_us: str | None = None
    phrase_type: PhraseType | None = None
    senses: list[AdminVocabularySense] = Field(default_factory=list)
    examples: list[AdminVocabularyExample] = Field(default_factory=list)
    source_name: str | None = None
    source_description: str | None = None
    source_kind: str | None = None


class AdminVocabularyStats(BaseModel):
    """管理后台首页统计。"""

    total: int = 0
    draft: int = 0
    pending: int = 0
    approved: int = 0
    rejected: int = 0
    published: int = 0
    unpublished: int = 0
    word_count: int = 0
    phrase_count: int = 0


class AdminSourceOut(BaseModel):
    """来源管理列表项。"""

    id: int
    kind: str
    name: str
    verification_status: str
    authorization_status: str
    is_active: bool
    item_count: int = 0


class AdminAuditLogOut(BaseModel):
    """审核日志项。"""

    id: int
    item_id: int | None
    admin_username: str
    action: str
    note: str | None = None
    before_snapshot: str | None = None
    after_snapshot: str | None = None
    created_at: datetime


class AdminLoginOut(BaseModel):
    """登录成功返回信息。"""

    username: str
    role: str


# ============================================================
# 写操作请求体
# ============================================================

class AdminSenseIn(BaseModel):
    """编辑时的释义输入。"""

    part_of_speech: PartOfSpeech | None = None
    meaning_cn: str
    usage_note: str | None = None


class AdminExampleIn(BaseModel):
    """编辑时的例句输入。"""

    english_text: str
    chinese_text: str
    target_text: str = ""
    target_start: int = 0
    target_end: int = 0


class AdminItemEditIn(BaseModel):
    """编辑词条请求体。

    - ``headword``：单词为词头；词组为词组原文（text）。
    - ``phrase_type``：词组类型（仅词组生效）。
    """

    headword: str | None = None
    phonetic_br: str | None = None
    phonetic_us: str | None = None
    phrase_type: PhraseType | None = None
    difficulty: VocabularyDifficulty | None = None
    senses: list[AdminSenseIn] | None = None
    examples: list[AdminExampleIn] | None = None
    topics: list[VocabularyTopic] | None = None
    exam_types: list[ExamType] | None = None
    note: str | None = None


class AdminReviewActionIn(BaseModel):
    """审核动作请求体。"""

    note: str | None = None


class AdminBatchPublishIn(BaseModel):
    """批量发布请求体（ids 为预览确认后的条目 id 列表）。"""

    ids: list[int]
    note: str | None = None


class AdminBatchPreviewOut(BaseModel):
    """批量发布预览结果。"""

    count: int
    ids: list[int]
