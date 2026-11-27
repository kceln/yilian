"""学习中心（文章 / 句子 / 标注）的 API 数据结构。

所有返回值都是 Pydantic 模型，SQLAlchemy ORM 对象不会直接暴露给前端。
中文展示名由 app.core.taxonomy 统一提供，以 computed_field 形式输出。
"""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, computed_field

from app.core.taxonomy import (
    ANNOTATION_TYPE_LABELS,
    CATEGORY_LABELS,
    LEVEL_LABELS,
    SOURCE_TYPE_LABELS,
)
from app.models.article import (
    AnnotationType,
    ArticleCategory,
    ArticleLevel,
    ArticleStatus,
    ContentSourceType,
)


class TaxonomyOption(BaseModel):
    """筛选项。"""

    code: str = Field(description="枚举代码，用于筛选参数")
    label: str = Field(description="中文展示名")


class ArticleTaxonomy(BaseModel):
    """筛选栏所需的分类 / 难度字典。"""

    categories: list[TaxonomyOption]
    levels: list[TaxonomyOption]


class ArticleAnnotationOut(BaseModel):
    """句子中的一条重点标注。"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    annotation_type: AnnotationType
    english_start: int = Field(description="英文起始偏移（Unicode 码点，含）")
    english_end: int = Field(description="英文结束偏移（Unicode 码点，不含）")
    chinese_start: int = Field(description="中文起始偏移（Unicode 码点，含）")
    chinese_end: int = Field(description="中文结束偏移（Unicode 码点，不含）")
    english_text: str
    chinese_text: str
    part_of_speech: str | None = None
    meaning: str
    explanation: str | None = None
    example_en: str | None = None
    example_zh: str | None = None
    sort_order: int

    @computed_field  # type: ignore[prop-decorator]
    @property
    def annotation_type_label(self) -> str:
        return ANNOTATION_TYPE_LABELS[self.annotation_type]


class ArticleSentenceOut(BaseModel):
    """一组中英文对应句子。"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    paragraph_index: int
    sentence_index: int
    chinese_text: str
    english_text: str
    explanation: str | None = None
    sort_order: int
    annotations: list[ArticleAnnotationOut] = Field(default_factory=list)


class ArticleListItem(BaseModel):
    """列表页单条文章。"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    title: str
    subtitle: str | None = None
    summary: str
    category: ArticleCategory
    level: ArticleLevel
    estimated_minutes: int
    source_type: ContentSourceType
    source_label: str
    exam_type: str | None = None
    exam_year: int | None = None
    created_at: datetime

    @computed_field  # type: ignore[prop-decorator]
    @property
    def category_label(self) -> str:
        return CATEGORY_LABELS[self.category]

    @computed_field  # type: ignore[prop-decorator]
    @property
    def level_label(self) -> str:
        return LEVEL_LABELS[self.level]

    @computed_field  # type: ignore[prop-decorator]
    @property
    def source_type_label(self) -> str:
        return SOURCE_TYPE_LABELS[self.source_type]


class AnnotationStats(BaseModel):
    """文章标注统计，供详情页头部展示。"""

    vocabulary: int = 0
    phrase: int = 0
    sentence_pattern: int = 0
    total: int = 0


class ArticleStats(BaseModel):
    """文章体量统计。"""

    paragraph_count: int = 0
    sentence_count: int = 0
    annotations: AnnotationStats = Field(default_factory=AnnotationStats)


class ArticleDetail(ArticleListItem):
    """详情页：文章信息 + 按段落/句子顺序排列的双语内容。"""

    status: ArticleStatus
    sentences: list[ArticleSentenceOut] = Field(default_factory=list)

    @computed_field  # type: ignore[prop-decorator]
    @property
    def stats(self) -> ArticleStats:
        counts = AnnotationStats()
        paragraphs = {item.paragraph_index for item in self.sentences}
        for sentence in self.sentences:
            for annotation in sentence.annotations:
                if annotation.annotation_type is AnnotationType.VOCABULARY:
                    counts.vocabulary += 1
                elif annotation.annotation_type is AnnotationType.PHRASE:
                    counts.phrase += 1
                else:
                    counts.sentence_pattern += 1
                counts.total += 1
        return ArticleStats(
            paragraph_count=len(paragraphs),
            sentence_count=len(self.sentences),
            annotations=counts,
        )
