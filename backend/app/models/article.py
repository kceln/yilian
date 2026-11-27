"""学习中心内容模型：文章 / 句子 / 重点标注。

设计要点
--------
1. 一条 ArticleSentence 代表一组**相互对应**的中英文句子，而不是整篇双语大字段，
   这样前端才能做到逐句联动高亮。
2. 重点标注（ArticleAnnotation）用**字符区间**锚定原文，而不是保存替换后的 HTML，
   前端渲染时按区间切片，既避免 XSS，也不会因标注长度变化而错位。
3. 枚举值一律存字符串代码（category=traditional_culture 等），中文展示名放在
   app/core/taxonomy.py 统一维护，方便将来做多语言或改名。
"""

from __future__ import annotations

from enum import Enum

from sqlalchemy import Enum as SqlEnum
from sqlalchemy import ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.base import TimestampMixin


class ContentSourceType(str, Enum):
    """内容来源类型。

    严禁把平台原创 / AI 生成的内容标记为 past_exam：
    只有具备可靠出处的真实历年真题才允许使用该值。
    教材配套素材同样不得标为 past_exam，一律使用 textbook 并写清书名。
    """

    ORIGINAL = "original"
    PAST_EXAM = "past_exam"
    TEXTBOOK = "textbook"


class ArticleStatus(str, Enum):
    """文章发布状态。普通接口只暴露 published。"""

    DRAFT = "draft"
    PUBLISHED = "published"


class ArticleCategory(str, Enum):
    """文章分类。"""

    TRADITIONAL_CULTURE = "traditional_culture"
    CHINESE_HISTORY = "chinese_history"
    SOCIAL_DEVELOPMENT = "social_development"
    TECHNOLOGY_INNOVATION = "technology_innovation"
    EDUCATION_CULTURE = "education_culture"
    ECOLOGY_ENVIRONMENT = "ecology_environment"


class ArticleLevel(str, Enum):
    """难度等级。"""

    CET4_BASIC = "cet4_basic"
    CET4_ADVANCED = "cet4_advanced"
    CET6_ADVANCED = "cet6_advanced"


class AnnotationType(str, Enum):
    """重点标注类型。"""

    VOCABULARY = "vocabulary"
    PHRASE = "phrase"
    SENTENCE_PATTERN = "sentence_pattern"


def _enum_column(enum_cls: type[Enum], name: str):
    """统一的枚举列定义：存 VARCHAR，不用数据库原生 ENUM。

    SQLite 没有原生 ENUM，PostgreSQL 的原生 ENUM 在后续增删枚举值时迁移成本很高，
    因此统一用 VARCHAR + Python 侧校验，两种数据库行为一致。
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
        nullable=False,
    )


class Article(TimestampMixin, Base):
    """双语文章。"""

    __tablename__ = "articles"
    __table_args__ = (
        # 列表页最常见的三种筛选组合
        Index("ix_articles_status_category", "status", "category"),
        Index("ix_articles_status_level", "status", "level"),
        Index("ix_articles_status_created", "status", "created_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    slug: Mapped[str] = mapped_column(
        String(120), unique=True, index=True, nullable=False, comment="文章唯一标识"
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False, comment="文章标题")
    subtitle: Mapped[str | None] = mapped_column(
        String(200), nullable=True, comment="文章副标题"
    )
    summary: Mapped[str] = mapped_column(
        String(500), nullable=False, comment="文章简介"
    )

    category: Mapped[ArticleCategory] = _enum_column(
        ArticleCategory, "article_category"
    )
    level: Mapped[ArticleLevel] = _enum_column(ArticleLevel, "article_level")
    estimated_minutes: Mapped[int] = mapped_column(
        Integer, nullable=False, default=10, comment="预计学习时间（分钟）"
    )

    source_type: Mapped[ContentSourceType] = _enum_column(
        ContentSourceType, "content_source_type"
    )
    source_label: Mapped[str] = mapped_column(
        String(200), nullable=False, comment="来源说明，如“平台原创练习素材，非历年真题”"
    )
    exam_type: Mapped[str | None] = mapped_column(
        String(32), nullable=True, comment="适用考试类型，原创素材为空"
    )
    exam_year: Mapped[int | None] = mapped_column(
        Integer, nullable=True, comment="真题年份，原创素材为空"
    )

    status: Mapped[ArticleStatus] = mapped_column(
        SqlEnum(
            ArticleStatus,
            native_enum=False,
            length=16,
            validate_strings=True,
            values_callable=lambda items: [item.value for item in items],
            name="article_status",
        ),
        nullable=False,
        default=ArticleStatus.PUBLISHED,
        index=True,
        comment="发布状态",
    )

    sentences: Mapped[list[ArticleSentence]] = relationship(
        back_populates="article",
        cascade="all, delete-orphan",
        order_by="ArticleSentence.sort_order",
    )

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<Article {self.slug}>"


class ArticleSentence(Base):
    """一组中英文对应句子。"""

    __tablename__ = "article_sentences"
    __table_args__ = (
        Index("ix_article_sentences_article_sort", "article_id", "sort_order"),
        Index("ix_article_sentences_article_para", "article_id", "paragraph_index"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    article_id: Mapped[int] = mapped_column(
        ForeignKey("articles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="所属文章",
    )
    paragraph_index: Mapped[int] = mapped_column(
        Integer, nullable=False, comment="段落序号，从 0 开始"
    )
    sentence_index: Mapped[int] = mapped_column(
        Integer, nullable=False, comment="段落内句子序号，从 0 开始"
    )
    chinese_text: Mapped[str] = mapped_column(Text, nullable=False, comment="中文原文")
    english_text: Mapped[str] = mapped_column(
        Text, nullable=False, comment="对应英文译文"
    )
    explanation: Mapped[str | None] = mapped_column(
        Text, nullable=True, comment="本句翻译思路"
    )
    sort_order: Mapped[int] = mapped_column(
        Integer, nullable=False, comment="全局排序序号，从 0 开始"
    )

    article: Mapped[Article] = relationship(back_populates="sentences")
    annotations: Mapped[list[ArticleAnnotation]] = relationship(
        back_populates="sentence",
        cascade="all, delete-orphan",
        order_by="ArticleAnnotation.sort_order",
    )

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<ArticleSentence {self.article_id}/{self.sort_order}>"


class ArticleAnnotation(Base):
    """句子中的重点词汇 / 短语 / 句型标注。

    english_start/end 与 chinese_start/end 均为 **Unicode 码点偏移**、左闭右开区间，
    坐标约定详见 app/services/content_validation.py。
    """

    __tablename__ = "article_annotations"
    __table_args__ = (
        Index("ix_article_annotations_sentence_sort", "sentence_id", "sort_order"),
        Index("ix_article_annotations_sentence_type", "sentence_id", "annotation_type"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    sentence_id: Mapped[int] = mapped_column(
        ForeignKey("article_sentences.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="所属句子",
    )
    annotation_type: Mapped[AnnotationType] = _enum_column(
        AnnotationType, "annotation_type"
    )

    english_start: Mapped[int] = mapped_column(
        Integer, nullable=False, comment="英文重点起始偏移（码点，含）"
    )
    english_end: Mapped[int] = mapped_column(
        Integer, nullable=False, comment="英文重点结束偏移（码点，不含）"
    )
    chinese_start: Mapped[int] = mapped_column(
        Integer, nullable=False, comment="中文对应内容起始偏移（码点，含）"
    )
    chinese_end: Mapped[int] = mapped_column(
        Integer, nullable=False, comment="中文对应内容结束偏移（码点，不含）"
    )

    english_text: Mapped[str] = mapped_column(
        String(300), nullable=False, comment="英文重点内容（须与区间切片一致）"
    )
    chinese_text: Mapped[str] = mapped_column(
        String(300), nullable=False, comment="中文对应内容（须与区间切片一致）"
    )

    part_of_speech: Mapped[str | None] = mapped_column(
        String(32), nullable=True, comment="词性"
    )
    meaning: Mapped[str] = mapped_column(String(300), nullable=False, comment="释义")
    explanation: Mapped[str | None] = mapped_column(
        Text, nullable=True, comment="详细解析 / 翻译技巧"
    )
    example_en: Mapped[str | None] = mapped_column(
        String(500), nullable=True, comment="英文例句"
    )
    example_zh: Mapped[str | None] = mapped_column(
        String(500), nullable=True, comment="中文例句"
    )
    sort_order: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, comment="句内排序序号"
    )

    sentence: Mapped[ArticleSentence] = relationship(back_populates="annotations")

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<ArticleAnnotation {self.annotation_type} {self.english_text!r}>"
