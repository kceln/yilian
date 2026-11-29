"""把 409 条文章标注转成词汇库草稿条目（阶段九：扩充词汇储备）。

职责边界：
- **只读** `article_annotations` / `articles` / `article_sentences`，不修改它们。
- 只写入 `vocabulary_*` / `translation_*` 相关表。
- 所有新条目统一 `review_status = draft`、`is_published = false`，不自动上架。
- 保留 `evidence_annotation_id` 追溯来源；句型（sentence_pattern）不进库。
- 词头做**屈折归一化**（复数/过去式/三单/现在分词 → 原形），避免词形变化成为词头。

用法::

    python -m scripts.convert_annotations                    # 幂等导入
    python -m scripts.convert_annotations --dry-run          # 只校验不落库
    python -m scripts.convert_annotations --report           # 逐条报告
"""

from __future__ import annotations

import argparse
import logging
from collections import Counter, defaultdict
from dataclasses import dataclass, field

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models.article import ArticleAnnotation, AnnotationType
from app.models.practice import AuthorizationStatus, ExamType, VerificationStatus
from app.models.vocabulary import (
    ContentReviewStatus,
    CreationMethod,
    PartOfSpeech,
    PhraseType,
    TranslationPhrase,
    TranslationPhraseSense,
    TranslationVocabulary,
    TranslationVocabularySense,
    VocabularyDifficulty,
    VocabularyItem,
    VocabularyItemExamType,
    VocabularyItemExample,
    VocabularyItemSource,
    VocabularyItemTopic,
    VocabularyItemType,
    VocabularySource,
    VocabularySourceKind,
    VocabularyTopic,
)

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger("convert_annotations")

SOURCE_NAME = "学习中心文章标注"
SOURCE_DESCRIPTION = "来自学习中心双语文章的原文重点标注，经人工编写释义与例句。"
SOURCE_VERIFICATION_NOTE = "标注原文可追溯至对应文章与句子，无需外部核验。"

# 屈折形式 → 原形（只收录能可靠判定的屈折，派生名词/形容词保留原样）
HEADWORD_LEMMA = {
    "vehicles": "vehicle",
    "customs": "custom",
    "faded": "fade",
    "rooftops": "rooftop",
    "approved": "approve",
    "signifies": "signify",
    "surrounding": "surround",
    "adopted": "adopt",
    "ordered": "order",
    "symbolises": "symbolise",
    "lyrics": "lyric",
    "stipulates": "stipulate",
    "twinkling": "twinkle",
    "stroked": "stroke",
    "hideouts": "hideout",
    "utensils": "utensil",
    "forbidden": "forbid",
    "riddles": "riddle",
    "mourning": "mourn",
    "advocated": "advocate",
    "deposed": "depose",
    "sachets": "sachet",
    "seasonings": "seasoning",
    "combines": "combine",
    "condiments": "condiment",
    "utilised": "utilise",
    "designations": "designation",
    "practised": "practise",
    "comprises": "comprise",
    "taboos": "taboo",
    "locality": "locality",
}

# 词性归一化（自由文本 → 标准 PartOfSpeech）
POS_MAP = {
    "n.": PartOfSpeech.NOUN,
    "名词": PartOfSpeech.NOUN,
    "v.": PartOfSpeech.VERB,
    "动词": PartOfSpeech.VERB,
    "adj.": PartOfSpeech.ADJECTIVE,
    "adv.": PartOfSpeech.ADVERB,
    "prep.": PartOfSpeech.PREPOSITION,
    "v.-ing": PartOfSpeech.VERB,
    "v.（过去分词）": PartOfSpeech.VERB,
}

# 词性补全：标注词性为空、但可从释义可靠判定的单词
POS_OVERRIDE = {
    "combine": PartOfSpeech.VERB,
    "whereas": PartOfSpeech.CONJUNCTION,
}

# 词组类型（自由文本词性 → PhraseType）
PHRASE_TYPE_MAP = {
    "名词短语": PhraseType.NOUN_PHRASE,
    "名词性短语": PhraseType.NOUN_PHRASE,
    "动词短语": PhraseType.VERB_PHRASE,
    "介词短语": PhraseType.PREP_PHRASE,
    "形容词短语": PhraseType.ADJ_PHRASE,
    "副词短语": PhraseType.ADV_PHRASE,
    "动名词短语": PhraseType.NOUN_PHRASE,
    "分词短语": PhraseType.VERB_PHRASE,
    "过去分词短语": PhraseType.VERB_PHRASE,
    "固定搭配": PhraseType.FIXED_EXPRESSION,
    "固定结构": PhraseType.FIXED_EXPRESSION,
}

# 文章 slug 前缀 → 词汇主题（依据文章标题语义，比文章 category 更细）
ARTICLE_SLUG_TOPIC_MAP = {
    "chinese-traditional-festivals": VocabularyTopic.TRADITIONAL_FESTIVALS,
    "textbook-ch07": VocabularyTopic.TRADITIONAL_FESTIVALS,
    "textbook-ch08": VocabularyTopic.FOOD_CULTURE,
    "textbook-overview-national-symbols": VocabularyTopic.HISTORY,
    "textbook-overview-capital-geography": VocabularyTopic.SOCIAL_LIFE,
    "china-high-speed-rail": VocabularyTopic.SCIENCE_TECHNOLOGY,
    "urban-green-space": VocabularyTopic.ECOLOGY_ENVIRONMENT,
}


def _normalize(text: str) -> str:
    return " ".join(text.strip().lower().split())


def _resolve_topic(slug: str) -> VocabularyTopic:
    for prefix, topic in ARTICLE_SLUG_TOPIC_MAP.items():
        if slug.startswith(prefix):
            return topic
    return VocabularyTopic.TRADITIONAL_CULTURE


@dataclass
class ConvertResult:
    created: int = 0
    skipped_existing: int = 0
    merged_source: int = 0
    skipped_sentence_pattern: int = 0
    failed: int = 0
    messages: list[str] = field(default_factory=list)


def _get_or_create_source(session: Session) -> VocabularySource:
    source = session.scalar(
        select(VocabularySource).where(VocabularySource.name == SOURCE_NAME)
    )
    if source is not None:
        return source
    source = VocabularySource(
        kind=VocabularySourceKind.TEXTBOOK,
        name=SOURCE_NAME,
        description=SOURCE_DESCRIPTION,
        verification_status=VerificationStatus.VERIFIED,
        verification_note=SOURCE_VERIFICATION_NOTE,
        authorization_status=AuthorizationStatus.AUTHORIZED,
        authorization_scope="公开（平台自有学习中心内容，平台自身拥有整理权）",
        authorization_note="学习中心文章为平台整理内容，标注可公开用于词汇教学。",
        is_active=True,
    )
    session.add(source)
    session.flush()
    return source


def _normalize_headword(text: str) -> str:
    """词头归一化：小写 + 屈折还原。"""
    key = _normalize(text)
    return HEADWORD_LEMMA.get(key, key)


def _build_item(
    annotation: ArticleAnnotation,
    topic: VocabularyTopic,
) -> tuple[VocabularyItem, list[VocabularyItemExample], list[str]]:
    """把一条标注转成 ORM 对象（不写库，由调用方处理查重/合并）。"""
    errors: list[str] = []
    text = (annotation.english_text or "").strip()
    meaning = (annotation.meaning or "").strip()
    pos_text = (annotation.part_of_speech or "").strip()

    is_word = " " not in text
    item_type = VocabularyItemType.WORD if is_word else VocabularyItemType.PHRASE

    item = VocabularyItem(
        item_type=item_type,
        difficulty=VocabularyDifficulty.INTERMEDIATE,
        review_status=ContentReviewStatus.DRAFT,
        is_published=False,
        created_via=CreationMethod.IMPORTED,
        sort_order=0,
    )

    # 词头：单词做屈折归一化，词组保留原文（小写单空格）
    if is_word:
        headword = _normalize_headword(text)
    else:
        headword = _normalize(text)

    # 释义与词性
    senses: list = []
    if is_word:
        pos = POS_OVERRIDE.get(headword, POS_MAP.get(pos_text))
        senses.append(
            TranslationVocabularySense(
                part_of_speech=pos,
                meaning_cn=meaning,
                sort_order=0,
            )
        )
    else:
        phrase_type = PHRASE_TYPE_MAP.get(pos_text, PhraseType.VERB_PHRASE)
        senses.append(TranslationPhraseSense(meaning_cn=meaning, sort_order=0))

    # 例句：优先标注自带 example_en，否则用所属句子的英文原文
    examples: list[VocabularyItemExample] = []
    en_example = (annotation.example_en or "").strip()
    zh_example = (annotation.example_zh or "").strip()
    if en_example and zh_example:
        offsets = _target_offsets(en_example, headword, text)
        if offsets is None:
            # 例句里找不到目标词，跳过例句但不算致命错误
            logger.warning("标注 %s 例句找不到目标词 %s，跳过例句", annotation.id, headword)
        else:
            start, end = offsets
            examples.append(
                VocabularyItemExample(
                    english_text=en_example,
                    chinese_text=zh_example,
                    target_text=en_example[start:end],
                    target_start=start,
                    target_end=end,
                    sort_order=0,
                )
            )
    # 若无自带例句，回退用所属句子的英文 + 中文
    if not examples and annotation.sentence is not None:
        sent = annotation.sentence
        en_sent = sent.english_text
        zh_sent = sent.chinese_text
        offsets = _target_offsets(en_sent, headword, text)
        if offsets is not None and zh_sent:
            start, end = offsets
            examples.append(
                VocabularyItemExample(
                    english_text=en_sent,
                    chinese_text=zh_sent,
                    target_text=en_sent[start:end],
                    target_start=start,
                    target_end=end,
                    sort_order=0,
                )
            )

    return item, headword, senses, phrase_type if not is_word else None, examples, errors


def _target_offsets(english_text: str, headword: str, raw_text: str) -> tuple[int, int] | None:
    """在例句中定位目标词：优先用原标注形态（raw_text），找不到再回退 headword。"""
    for needle in (raw_text.strip().lower(), headword.lower()):
        idx = english_text.lower().find(needle)
        if idx >= 0:
            return idx, idx + len(needle)
    return None


def convert_annotations(session: Session, *, dry_run: bool = False) -> ConvertResult:
    result = ConvertResult()
    source = _get_or_create_source(session)

    # 现有词 / 词组 normalized 集合（含阶段八已导入的 50 条）
    existing_vocab: dict[str, int] = {
        _normalize(n): i
        for i, n in session.execute(
            select(TranslationVocabulary.id, TranslationVocabulary.normalized)
        ).all()
    }
    existing_phrase: dict[str, int] = {
        _normalize(n): i
        for i, n in session.execute(
            select(TranslationPhrase.id, TranslationPhrase.normalized)
        ).all()
    }

    # 本批内已处理过的 normalized（防止同一批内重复）
    batch_vocab: dict[str, int] = {}
    batch_phrase: dict[str, int] = {}

    # 需要 sentence / article 关联，用 selectinload 避免 N+1
    from sqlalchemy.orm import selectinload

    annotations = list(
        session.scalars(
            select(ArticleAnnotation)
            .options(selectinload(ArticleAnnotation.sentence))
            .order_by(ArticleAnnotation.id)
        ).all()
    )

    # 预加载文章 slug（sentence -> article）
    from app.models.article import ArticleSentence

    article_slug: dict[int, str] = {}
    for ann in annotations:
        if ann.sentence is not None and ann.sentence.article_id not in article_slug:
            pass
    # 简化：直接从 sentence 拿 article_id，再查 slug
    article_ids = {ann.sentence.article_id for ann in annotations if ann.sentence is not None}
    from app.models.article import Article

    id_to_slug: dict[int, str] = {
        a_id: slug
        for a_id, slug in session.execute(
            select(Article.id, Article.slug).where(Article.id.in_(article_ids))
        ).all()
    }

    for ann in annotations:
        # 句型不进库
        if ann.annotation_type is AnnotationType.SENTENCE_PATTERN:
            result.skipped_sentence_pattern += 1
            continue

        text = (ann.english_text or "").strip()
        meaning = (ann.meaning or "").strip()
        if not text or not meaning:
            result.failed += 1
            result.messages.append(f"失败：标注 {ann.id} 缺英文或释义")
            continue

        is_word = " " not in text
        slug = ""
        if ann.sentence is not None:
            slug = id_to_slug.get(ann.sentence.article_id, "")
        topic = _resolve_topic(slug)

        item, headword, senses, phrase_type, examples, errors = _build_item(ann, topic)
        if errors:
            result.failed += 1
            result.messages.extend(f"失败：标注 {ann.id} — {e}" for e in errors)
            continue

        normalized = _normalize(headword)
        label = f"[{'word' if is_word else 'phrase'}] {headword}"

        # 查重：现有库 + 本批内
        if is_word:
            if normalized in existing_vocab:
                result.merged_source += 1
                if not dry_run:
                    _link_source(session, existing_vocab[normalized], source.id, ann.id)
                result.messages.append(f"合并来源：{label} → 现有条目 {existing_vocab[normalized]}")
                continue
            if normalized in batch_vocab:
                result.merged_source += 1
                if not dry_run:
                    _link_source(session, batch_vocab[normalized], source.id, ann.id)
                result.messages.append(f"合并来源：{label} → 本批条目 {batch_vocab[normalized]}")
                continue
        else:
            if normalized in existing_phrase:
                result.merged_source += 1
                if not dry_run:
                    _link_source(session, existing_phrase[normalized], source.id, ann.id)
                result.messages.append(f"合并来源：{label} → 现有条目 {existing_phrase[normalized]}")
                continue
            if normalized in batch_phrase:
                result.merged_source += 1
                if not dry_run:
                    _link_source(session, batch_phrase[normalized], source.id, ann.id)
                result.messages.append(f"合并来源：{label} → 本批条目 {batch_phrase[normalized]}")
                continue

        if dry_run:
            result.created += 1
            result.messages.append(f"（dry-run）将导入：{label}")
            continue

        try:
            with session.begin_nested():
                if is_word:
                    vocab = TranslationVocabulary(
                        headword=headword, normalized=normalized
                    )
                    vocab.senses.extend(senses)
                    item.vocabulary = vocab
                else:
                    phrase = TranslationPhrase(
                        text=headword, normalized=normalized, phrase_type=phrase_type
                    )
                    phrase.senses.extend(senses)
                    item.phrase = phrase
                item.examples.extend(examples)
                session.add(item)
                session.flush()

                # 主题、级别、来源关联
                session.add(VocabularyItemTopic(item_id=item.id, topic=topic))
                session.add(VocabularyItemExamType(item_id=item.id, exam_type=ExamType.CET4))
                session.add(
                    VocabularyItemSource(
                        item_id=item.id,
                        source_id=source.id,
                        evidence_annotation_id=ann.id,
                        is_primary=True,
                    )
                )
        except Exception as exc:  # noqa: BLE001
            result.failed += 1
            result.messages.append(f"失败：{label} — {exc}")
            continue

        result.created += 1
        result.messages.append(f"导入：{label}")
        if is_word:
            batch_vocab[normalized] = item.id
        else:
            batch_phrase[normalized] = item.id

    if not dry_run:
        session.commit()
    return result


def _link_source(session: Session, item_id: int, source_id: int, annotation_id: int) -> None:
    """为已存在的条目追加一条来源关联（合并来源追溯）。"""
    from sqlalchemy import select as _select

    existing = session.scalar(
        _select(VocabularyItemSource).where(
            VocabularyItemSource.item_id == item_id,
            VocabularyItemSource.source_id == source_id,
        )
    )
    if existing is not None:
        # 已有该来源，不重复添加
        return
    session.add(
        VocabularyItemSource(
            item_id=item_id,
            source_id=source_id,
            evidence_annotation_id=annotation_id,
            is_primary=False,
        )
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="把文章标注转成词汇库草稿条目（幂等）")
    parser.add_argument("--dry-run", action="store_true", help="只校验不落库")
    parser.add_argument("--report", action="store_true", help="打印逐条结果")
    args = parser.parse_args()

    with SessionLocal() as session:
        result = convert_annotations(session, dry_run=args.dry_run)

    print("=" * 64)
    print(
        f"新增 {result.created}，跳过(句型) {result.skipped_sentence_pattern}，"
        f"合并来源 {result.merged_source}，失败 {result.failed}"
    )
    if args.report:
        for msg in result.messages:
            print(f"  {msg}")
    if result.failed:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
