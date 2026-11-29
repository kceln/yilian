"""词汇库内容接口的数据结构。

词汇内容侧是公开接口（不需要 X-Client-Id），但**只下发已审核、已发布的条目**；
草稿、待审核、未发布的内容对普通用户一律视为不存在（宁缺勿假）。
中文展示名由 taxonomy 统一提供，前端不重复维护映射。
"""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, computed_field

from app.core.taxonomy import (
    EXAM_TYPE_LABELS,
    PART_OF_SPEECH_LABELS,
    PHRASE_TYPE_LABELS,
    VOCABULARY_DIFFICULTY_LABELS,
    VOCABULARY_ITEM_TYPE_LABELS,
    VOCABULARY_SOURCE_KIND_LABELS,
    VOCABULARY_TOPIC_LABELS,
)
from app.models.practice import ExamType
from app.models.study import MasteryStatus
from app.models.vocabulary import (
    PartOfSpeech,
    PhraseType,
    VocabularyDifficulty,
    VocabularyItemType,
    VocabularySourceKind,
    VocabularyTopic,
)
from app.schemas.article import TaxonomyOption


class VocabularyOption(TaxonomyOption):
    """筛选选项，附带当前可见条目数量。"""

    count: int = 0


class VocabularyTaxonomy(BaseModel):
    """词汇列表筛选栏字典：主题 / 级别 / 词性 / 类型 / 难度。"""

    topics: list[VocabularyOption]
    exam_types: list[VocabularyOption]
    parts_of_speech: list[VocabularyOption]
    item_types: list[VocabularyOption]
    difficulties: list[VocabularyOption]


class VocabularySenseOut(BaseModel):
    """一条释义（词性 + 中文释义）。词组释义词性为 null。"""

    part_of_speech: PartOfSpeech | None = None
    meaning_cn: str
    usage_note: str | None = None

    @computed_field  # type: ignore[prop-decorator]
    @property
    def part_of_speech_label(self) -> str | None:
        if self.part_of_speech is None:
            return None
        return PART_OF_SPEECH_LABELS.get(self.part_of_speech, self.part_of_speech.value)


class VocabularyExampleOut(BaseModel):
    """一条例句，带目标词在英文原文中的码点偏移。"""

    english_text: str
    chinese_text: str
    target_text: str
    target_start: int
    target_end: int


class VocabularyCollocationOut(BaseModel):
    """一条常见搭配（该词参与的词组或固定搭配）。"""

    item_id: int
    text: str
    phrase_type: PhraseType | None = None
    meaning_cn: str

    @computed_field  # type: ignore[prop-decorator]
    @property
    def phrase_type_label(self) -> str | None:
        if self.phrase_type is None:
            return None
        return PHRASE_TYPE_LABELS.get(self.phrase_type, self.phrase_type.value)


class MyVocabularyState(BaseModel):
    """我对某个词的复习状态（详情页返回，匿名用户恒为 null 或空）。"""

    status: MasteryStatus
    status_label: str
    step: int
    interval_days: int
    due_date: str | None = None
    lapse_count: int
    consecutive_correct: int


class VocabularyListItem(BaseModel):
    """词汇列表卡片。"""

    id: int
    item_type: VocabularyItemType
    # 单词用 headword，词组用 text；统一放 display_text 便于前端渲染
    display_text: str
    phonetic_br: str | None = None
    phonetic_us: str | None = None
    senses: list[VocabularySenseOut] = Field(default_factory=list)
    difficulty: VocabularyDifficulty
    topics: list[VocabularyTopic] = Field(default_factory=list)
    exam_types: list[ExamType] = Field(default_factory=list)
    source_kinds: list[VocabularySourceKind] = Field(default_factory=list)
    example_count: int = 0
    collocation_count: int = 0
    exam_count: int = 0

    @computed_field  # type: ignore[prop-decorator]
    @property
    def item_type_label(self) -> str:
        return VOCABULARY_ITEM_TYPE_LABELS[self.item_type]

    @computed_field  # type: ignore[prop-decorator]
    @property
    def difficulty_label(self) -> str:
        return VOCABULARY_DIFFICULTY_LABELS[self.difficulty]

    @computed_field  # type: ignore[prop-decorator]
    @property
    def topic_labels(self) -> list[str]:
        return [VOCABULARY_TOPIC_LABELS[t] for t in self.topics]

    @computed_field  # type: ignore[prop-decorator]
    @property
    def exam_type_labels(self) -> list[str]:
        return [EXAM_TYPE_LABELS[e] for e in self.exam_types]

    @computed_field  # type: ignore[prop-decorator]
    @property
    def source_kind_labels(self) -> list[str]:
        return [VOCABULARY_SOURCE_KIND_LABELS[s] for s in self.source_kinds]

    @computed_field  # type: ignore[prop-decorator]
    @property
    def primary_meaning(self) -> str:
        """列表卡片的主释义（第一条释义，缺省为空串）。"""
        if not self.senses:
            return ""
        return self.senses[0].meaning_cn


class VocabularyDetail(VocabularyListItem):
    """词汇详情：释义 + 例句 + 搭配 + 来源 + 我的状态。"""

    examples: list[VocabularyExampleOut] = Field(default_factory=list)
    collocations: list[VocabularyCollocationOut] = Field(default_factory=list)
    source_name: str | None = None
    source_description: str | None = None
    my_state: MyVocabularyState | None = None
