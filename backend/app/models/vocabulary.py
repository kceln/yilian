"""词汇库内容模型：学习条目 / 词条 / 词组 / 例句 / 关系 / 主题 / 来源 / 真题锚点。

设计要点
--------
1. **词和词组共用「学习条目」主表**（`vocabulary_items`），复习系统只认条目 id，
   一套代码同时管词和词组；词条（`translation_vocabularies`）与词组
   （`translation_phrases`）各有一张共享主键的一对一子表放专属属性。
2. **来源与授权分开登记**。`vocabulary_sources` 记录来源类别、核验状态、授权状态，
   授权（有没有权利使用）与考试信息核验（年份 / 月份 / 批次是否对得上）是两个
   独立维度；年份待核验 ≠ 没有授权。
3. **真实性靠约束不靠自觉**。真题锚点必须带中文原文的码点偏移证据，且只能链接
   `source_type=past_exam` 的题目；「真题出现次数」不存字段，由已核验链接实时统计。
4. 所有字符偏移均为 **Unicode 码点偏移、左闭右开区间**，沿用学习中心的约定。
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy import Enum as SqlEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.base import TimestampMixin
from app.models.practice import (
    AuthorizationStatus,
    ExamType,
    VerificationStatus,
)


class VocabularySourceKind(str, Enum):
    """词汇来源类别。"""

    ORIGINAL = "original"
    TEXTBOOK = "textbook"
    EXAM_MATERIAL = "exam_material"
    OTHER_MATERIAL = "other_material"


class VocabularyItemType(str, Enum):
    """学习条目类型：词 / 词组。"""

    WORD = "word"
    PHRASE = "phrase"


class VocabularyDifficulty(str, Enum):
    """词汇难度（编辑判断，不来自考试统计）。"""

    BASIC = "basic"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class ContentReviewStatus(str, Enum):
    """内容审核状态。"""

    DRAFT = "draft"
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class CreationMethod(str, Enum):
    """内容产生方式。"""

    MANUAL = "manual"
    IMPORTED = "imported"
    AI_ASSISTED = "ai_assisted"


class PartOfSpeech(str, Enum):
    """标准词性。"""

    NOUN = "n"
    VERB = "v"
    ADJECTIVE = "adj"
    ADVERB = "adv"
    PREPOSITION = "prep"
    CONJUNCTION = "conj"
    PRONOUN = "pron"
    NUMERAL = "num"
    ARTICLE = "art"
    INTERJECTION = "interj"
    AUXILIARY = "aux"


class PhraseType(str, Enum):
    """词组类型。"""

    VERB_PHRASE = "verb_phrase"
    NOUN_PHRASE = "noun_phrase"
    PREP_PHRASE = "prep_phrase"
    ADJ_PHRASE = "adj_phrase"
    ADV_PHRASE = "adv_phrase"
    FIXED_EXPRESSION = "fixed_expression"


class RelationType(str, Enum):
    """词汇关系类型（无向）。"""

    SYNONYM = "synonym"
    ANTONYM = "antonym"
    DERIVATIVE = "derivative"


class VocabularyTopic(str, Enum):
    """词汇库专属的十大主题。

    独立于题库的 `QuestionTopic`：题库主题服务「题目分类」，词汇主题服务
    「四六级翻译词汇主题归类」，两者语义不同、允许各自演化，互不影响。
    """

    TRADITIONAL_CULTURE = "traditional_culture"
    TRADITIONAL_FESTIVALS = "traditional_festivals"
    FOOD_CULTURE = "food_culture"
    ARCHITECTURE = "architecture"
    HISTORY = "history"
    EDUCATION = "education"
    SCIENCE_TECHNOLOGY = "science_technology"
    ECONOMY = "economy"
    ECOLOGY_ENVIRONMENT = "ecology_environment"
    SOCIAL_LIFE = "social_life"


def _enum_column(enum_cls: type[Enum], name: str, *, default=None, pk: bool = False):
    """统一的枚举列定义：存 VARCHAR，不用数据库原生 ENUM。"""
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
        primary_key=pk,
    )


class VocabularySource(TimestampMixin, Base):
    """来源登记：一份材料一条记录，授权与核验分开。"""

    __tablename__ = "vocabulary_sources"
    __table_args__ = (
        Index("ix_vocabulary_sources_kind", "kind"),
        Index("ix_vocabulary_sources_verification", "verification_status"),
        Index("ix_vocabulary_sources_authorization", "authorization_status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    kind: Mapped[VocabularySourceKind] = _enum_column(
        VocabularySourceKind, "vocabulary_source_kind"
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False, comment="来源名称")
    author_publisher: Mapped[str | None] = mapped_column(
        String(200), nullable=True, comment="作者 / 出版方"
    )
    edition_year: Mapped[str | None] = mapped_column(
        String(50), nullable=True, comment="版次、年份"
    )
    url: Mapped[str | None] = mapped_column(
        String(500), nullable=True, comment="可核对的公开地址"
    )
    description: Mapped[str] = mapped_column(
        Text, nullable=False, comment="这份材料是什么、怎么拿到的"
    )
    verification_status: Mapped[VerificationStatus] = _enum_column(
        VerificationStatus, "vocabulary_source_verification_status"
    )
    verification_note: Mapped[str | None] = mapped_column(
        Text, nullable=True, comment="核实依据。verified 时必填"
    )
    authorization_status: Mapped[AuthorizationStatus] = _enum_column(
        AuthorizationStatus, "vocabulary_source_authorization_status"
    )
    authorization_scope: Mapped[str | None] = mapped_column(
        String(500), nullable=True, comment="授权范围：授权方、允许用途、是否可公开"
    )
    authorization_note: Mapped[str | None] = mapped_column(
        Text, nullable=True, comment="授权依据"
    )
    exam_year_verified: Mapped[bool | None] = mapped_column(
        Boolean, nullable=True, comment="考试年份是否已核实（仅 exam_material 有意义）"
    )
    exam_month_verified: Mapped[bool | None] = mapped_column(
        Boolean, nullable=True, comment="考试月份是否已核实"
    )
    exam_session_verified: Mapped[bool | None] = mapped_column(
        Boolean, nullable=True, comment="考试批次是否已核实"
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default="1", comment="停用后不能被新内容引用"
    )

    item_links: Mapped[list["VocabularyItemSource"]] = relationship(
        back_populates="source",
    )

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<VocabularySource {self.kind} {self.name!r}>"


class VocabularyItem(TimestampMixin, Base):
    """词汇学习条目主表：词 / 词组共用。"""

    __tablename__ = "vocabulary_items"
    __table_args__ = (
        Index(
            "ix_vocabulary_items_pub_diff",
            "item_type",
            "is_published",
            "difficulty",
            "sort_order",
        ),
        Index("ix_vocabulary_items_pub_review", "is_published", "review_status"),
        Index("ix_vocabulary_items_review", "review_status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    item_type: Mapped[VocabularyItemType] = _enum_column(
        VocabularyItemType, "vocabulary_item_type"
    )
    difficulty: Mapped[VocabularyDifficulty] = _enum_column(
        VocabularyDifficulty, "vocabulary_difficulty"
    )
    review_status: Mapped[ContentReviewStatus] = _enum_column(
        ContentReviewStatus, "content_review_status", default=ContentReviewStatus.DRAFT
    )
    is_published: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default="0", comment="对学员可见"
    )
    created_via: Mapped[CreationMethod] = _enum_column(
        CreationMethod, "creation_method", default=CreationMethod.MANUAL
    )
    reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, comment="审核通过时间"
    )
    published_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, comment="最近一次发布时间"
    )
    unpublished_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, comment="最近一次下架时间；非空即已下架"
    )
    sort_order: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, comment="词表内的稳定顺序"
    )

    vocabulary: Mapped["TranslationVocabulary | None"] = relationship(
        back_populates="item",
        cascade="all, delete-orphan",
        uselist=False,
    )
    phrase: Mapped["TranslationPhrase | None"] = relationship(
        back_populates="item",
        cascade="all, delete-orphan",
        uselist=False,
    )
    examples: Mapped[list["VocabularyItemExample"]] = relationship(
        back_populates="item",
        cascade="all, delete-orphan",
        order_by="VocabularyItemExample.sort_order",
    )
    source_links: Mapped[list["VocabularyItemSource"]] = relationship(
        back_populates="item",
        cascade="all, delete-orphan",
    )
    exam_links: Mapped[list["VocabularyItemExamLink"]] = relationship(
        back_populates="item",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<VocabularyItem {self.item_type} #{self.id}>"


class TranslationVocabulary(Base):
    """单词专属信息（共享主键：id 即条目的 id）。"""

    __tablename__ = "translation_vocabularies"

    id: Mapped[int] = mapped_column(
        ForeignKey("vocabulary_items.id", ondelete="CASCADE"),
        primary_key=True,
        comment="共享主键，即学习条目的 id",
    )
    headword: Mapped[str] = mapped_column(
        String(100), nullable=False, comment="英文单词，展示形式"
    )
    normalized: Mapped[str] = mapped_column(
        String(100), nullable=False, unique=True, comment="小写、单空格，用于查重和匹配答案"
    )
    phonetic_br: Mapped[str | None] = mapped_column(
        String(100), nullable=True, comment="英式音标"
    )
    phonetic_us: Mapped[str | None] = mapped_column(
        String(100), nullable=True, comment="美式音标"
    )
    audio_key: Mapped[str | None] = mapped_column(
        String(200), nullable=True, comment="发音资源键。空 = 暂无音频"
    )

    item: Mapped[VocabularyItem] = relationship(back_populates="vocabulary")
    senses: Mapped[list["TranslationVocabularySense"]] = relationship(
        back_populates="vocabulary",
        cascade="all, delete-orphan",
        order_by="TranslationVocabularySense.sort_order",
    )

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<TranslationVocabulary {self.headword!r}>"


class TranslationVocabularySense(Base):
    """单词释义 + 词性（词性跟着释义走）。"""

    __tablename__ = "translation_vocabulary_senses"
    __table_args__ = (
        Index("ix_vocab_senses_vocab_sort", "vocabulary_id", "sort_order"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    vocabulary_id: Mapped[int] = mapped_column(
        ForeignKey("translation_vocabularies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="所属词条",
    )
    part_of_speech: Mapped[PartOfSpeech] = _enum_column(
        PartOfSpeech, "part_of_speech"
    )
    meaning_cn: Mapped[str] = mapped_column(
        String(300), nullable=False, comment="中文释义"
    )
    usage_note: Mapped[str | None] = mapped_column(
        String(200), nullable=True, comment="用法限制，如「常与 for 搭配」「常用复数」"
    )
    sort_order: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, comment="释义排序"
    )

    vocabulary: Mapped[TranslationVocabulary] = relationship(back_populates="senses")

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<TranslationVocabularySense {self.part_of_speech} {self.meaning_cn!r}>"


class TranslationPhrase(Base):
    """词组信息（共享主键）。"""

    __tablename__ = "translation_phrases"

    id: Mapped[int] = mapped_column(
        ForeignKey("vocabulary_items.id", ondelete="CASCADE"),
        primary_key=True,
        comment="共享主键，即学习条目的 id",
    )
    text: Mapped[str] = mapped_column(
        String(200), nullable=False, comment="词组原文，保留大小写"
    )
    normalized: Mapped[str] = mapped_column(
        String(200), nullable=False, unique=True, comment="小写、单空格，用于查重"
    )
    phrase_type: Mapped[PhraseType] = _enum_column(PhraseType, "phrase_type")

    item: Mapped[VocabularyItem] = relationship(back_populates="phrase")
    senses: Mapped[list["TranslationPhraseSense"]] = relationship(
        back_populates="phrase",
        cascade="all, delete-orphan",
        order_by="TranslationPhraseSense.sort_order",
    )
    heads: Mapped[list["TranslationPhraseHead"]] = relationship(
        back_populates="phrase",
        cascade="all, delete-orphan",
        order_by="TranslationPhraseHead.sort_order",
    )

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<TranslationPhrase {self.text!r}>"


class TranslationPhraseSense(Base):
    """词组释义。"""

    __tablename__ = "translation_phrase_senses"
    __table_args__ = (
        Index("ix_phrase_senses_phrase_sort", "phrase_id", "sort_order"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    phrase_id: Mapped[int] = mapped_column(
        ForeignKey("translation_phrases.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="所属词组",
    )
    meaning_cn: Mapped[str] = mapped_column(
        String(300), nullable=False, comment="中文释义"
    )
    usage_note: Mapped[str | None] = mapped_column(
        String(200), nullable=True, comment="用法 / 语境说明"
    )
    sort_order: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, comment="释义排序"
    )

    phrase: Mapped[TranslationPhrase] = relationship(back_populates="senses")

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<TranslationPhraseSense {self.meaning_cn!r}>"


class TranslationPhraseHead(Base):
    """词组 ↔ 词的关联（用于「某个词的常见搭配」反查）。"""

    __tablename__ = "translation_phrase_heads"
    __table_args__ = (
        Index("ix_phrase_heads_vocab", "vocabulary_id"),
    )

    phrase_id: Mapped[int] = mapped_column(
        ForeignKey("translation_phrases.id", ondelete="CASCADE"),
        primary_key=True,
        comment="词组",
    )
    vocabulary_id: Mapped[int] = mapped_column(
        ForeignKey("translation_vocabularies.id", ondelete="CASCADE"),
        primary_key=True,
        comment="构成词",
    )
    is_head: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default="0", comment="是否为中心词"
    )
    sort_order: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, comment="构成词排序"
    )

    phrase: Mapped[TranslationPhrase] = relationship(back_populates="heads")
    vocabulary: Mapped[TranslationVocabulary] = relationship()

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<TranslationPhraseHead {self.phrase_id}/{self.vocabulary_id}>"


class VocabularyItemExample(Base):
    """例句（中英文 + 目标词码点偏移）。"""

    __tablename__ = "vocabulary_item_examples"
    __table_args__ = (
        Index("ix_item_examples_item_sort", "item_id", "sort_order"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    item_id: Mapped[int] = mapped_column(
        ForeignKey("vocabulary_items.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="所属条目",
    )
    english_text: Mapped[str] = mapped_column(Text, nullable=False, comment="英文例句")
    chinese_text: Mapped[str] = mapped_column(Text, nullable=False, comment="中文翻译")
    target_text: Mapped[str] = mapped_column(
        String(200), nullable=False, comment="目标词在句中的实际形态，如 customs"
    )
    target_start: Mapped[int] = mapped_column(
        Integer, nullable=False, comment="目标词在 english_text 中的码点偏移（含）"
    )
    target_end: Mapped[int] = mapped_column(
        Integer, nullable=False, comment="目标词在 english_text 中的码点偏移（不含）"
    )
    source_id: Mapped[int | None] = mapped_column(
        ForeignKey("vocabulary_sources.id", ondelete="RESTRICT"),
        nullable=True,
        comment="来源登记；空 = 平台原创例句",
    )
    sort_order: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, comment="例句排序"
    )

    item: Mapped[VocabularyItem] = relationship(back_populates="examples")

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<VocabularyItemExample #{self.id}>"


class VocabularyItemRelation(Base):
    """同义 / 反义 / 派生关系（无向，约定 item_id_a < item_id_b）。"""

    __tablename__ = "vocabulary_item_relations"
    __table_args__ = (
        CheckConstraint("item_id_a < item_id_b", name="ck_vocab_relations_order"),
        UniqueConstraint(
            "item_id_a", "item_id_b", "relation_type", name="uq_vocab_relations_pair"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    item_id_a: Mapped[int] = mapped_column(
        ForeignKey("vocabulary_items.id", ondelete="CASCADE"),
        nullable=False,
        comment="关系一端（较小 id）",
    )
    item_id_b: Mapped[int] = mapped_column(
        ForeignKey("vocabulary_items.id", ondelete="CASCADE"),
        nullable=False,
        comment="关系另一端（较大 id）",
    )
    relation_type: Mapped[RelationType] = _enum_column(RelationType, "relation_type")
    note: Mapped[str | None] = mapped_column(
        Text, nullable=True, comment="辨析说明。同义关系做辨析练习时必填"
    )

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<VocabularyItemRelation {self.item_id_a}~{self.item_id_b} {self.relation_type}>"


class VocabularyItemTopic(Base):
    """词汇主题关联（词汇库专属 VocabularyTopic）。"""

    __tablename__ = "vocabulary_item_topics"
    __table_args__ = (
        Index("ix_item_topics_topic", "topic"),
    )

    item_id: Mapped[int] = mapped_column(
        ForeignKey("vocabulary_items.id", ondelete="CASCADE"),
        primary_key=True,
        comment="学习条目",
    )
    topic: Mapped[VocabularyTopic] = _enum_column(VocabularyTopic, "vocabulary_topic", pk=True)

    item: Mapped[VocabularyItem] = relationship()

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<VocabularyItemTopic {self.item_id}/{self.topic}>"


class VocabularyItemExamType(Base):
    """词汇适用考试级别（复用题库 ExamType）。"""

    __tablename__ = "vocabulary_item_exam_types"
    __table_args__ = (
        Index("ix_item_exam_types_exam", "exam_type"),
    )

    item_id: Mapped[int] = mapped_column(
        ForeignKey("vocabulary_items.id", ondelete="CASCADE"),
        primary_key=True,
        comment="学习条目",
    )
    exam_type: Mapped[ExamType] = _enum_column(ExamType, "exam_type", pk=True)

    item: Mapped[VocabularyItem] = relationship()

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<VocabularyItemExamType {self.item_id}/{self.exam_type}>"


class VocabularyItemSource(Base):
    """词汇与来源的关联，保留 evidence_annotation_id 追溯信息。"""

    __tablename__ = "vocabulary_item_sources"
    __table_args__ = (
        UniqueConstraint("item_id", "source_id", name="uq_item_source_pair"),
        Index("ix_item_sources_source", "source_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    item_id: Mapped[int] = mapped_column(
        ForeignKey("vocabulary_items.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="学习条目",
    )
    source_id: Mapped[int] = mapped_column(
        ForeignKey("vocabulary_sources.id", ondelete="RESTRICT"),
        nullable=False,
        comment="来源登记；被引用的来源不允许删除",
    )
    locator: Mapped[str | None] = mapped_column(
        String(200), nullable=True, comment="页码、章节、词条号"
    )
    note: Mapped[str | None] = mapped_column(Text, nullable=True, comment="补充说明")
    evidence_annotation_id: Mapped[int | None] = mapped_column(
        ForeignKey("article_annotations.id", ondelete="SET NULL"),
        nullable=True,
        unique=True,
        comment="这条词是从哪条标注转出来的；唯一保证同一条标注不会被转成两个词",
    )
    is_primary: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default="0", comment="是否为主要来源"
    )

    item: Mapped[VocabularyItem] = relationship(back_populates="source_links")
    source: Mapped[VocabularySource] = relationship(back_populates="item_links")

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<VocabularyItemSource {self.item_id}<-{self.source_id}>"


class VocabularyItemExamLink(Base):
    """词汇与真题的关联，保留可核验的中文锚点偏移证据。"""

    __tablename__ = "vocabulary_item_exam_links"
    __table_args__ = (
        UniqueConstraint(
            "item_id", "question_id", "chinese_start", name="uq_exam_link_anchor"
        ),
        Index("ix_item_exam_links_question", "question_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    item_id: Mapped[int] = mapped_column(
        ForeignKey("vocabulary_items.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="学习条目",
    )
    question_id: Mapped[int] = mapped_column(
        ForeignKey("translation_questions.id", ondelete="CASCADE"),
        nullable=False,
        comment="真题题目；只允许链接 source_type=past_exam 的题目",
    )
    chinese_text: Mapped[str] = mapped_column(
        String(100), nullable=False, comment="中文原文里对应的说法，如「农历」「起着重要作用」"
    )
    chinese_start: Mapped[int] = mapped_column(
        Integer, nullable=False, comment="该说法在题目 chinese_text 中的码点偏移（含）"
    )
    chinese_end: Mapped[int] = mapped_column(
        Integer, nullable=False, comment="该说法在题目 chinese_text 中的码点偏移（不含）"
    )
    note: Mapped[str | None] = mapped_column(Text, nullable=True, comment="考点说明")

    item: Mapped[VocabularyItem] = relationship(back_populates="exam_links")

    def __repr__(self) -> str:  # pragma: no cover - 调试辅助
        return f"<VocabularyItemExamLink {self.item_id}->{self.question_id}>"
