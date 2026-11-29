"""导入首批原创教学词汇（阶段八）。

用法::

    python -m scripts.import_vocabulary                    # 幂等导入（已存在则跳过）
    python -m scripts.import_vocabulary --dry-run          # 只校验不落库
    python -m scripts.import_vocabulary --report           # 额外打印逐条结果

职责边界：
- 只写入 `vocabulary_*` / `translation_*` 相关表，不碰文章、题目、练习记录。
- 所有条目统一 `review_status = draft`、`is_published = false`，**不自动上架**。
- 来源统一登记为「译练 CET 原创教学词汇」（original / verified / authorized）。
- 绝不虚构真题次数：不写 `vocabulary_item_exam_links`。

导入期校验（区分草稿与上架）：
- 草稿允许信息不完整，但必须能构成合法条目（有 headword / 至少一条释义）。
- 上架（is_published）才强制要求来源、适用级别；本脚本只写草稿，不触发上架校验。
- 例句目标词偏移必须与 `english_text` 切片一致。
- `normalized` 唯一冲突：按 headword 归一化查重，已存在则跳过（幂等）。
"""

from __future__ import annotations

import argparse
import logging
from dataclasses import dataclass, field

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.content.vocabulary_extension import VOCABULARY_EXTENSION
from app.content.vocabulary_seed import VOCABULARY_ITEMS
from app.db.session import SessionLocal
from app.models.practice import (
    AuthorizationStatus,
    ExamType,
    VerificationStatus,
)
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
logger = logging.getLogger("import_vocabulary")

SOURCE_NAME = "译练 CET 原创教学词汇"
SOURCE_DESCRIPTION = "平台原创整理的四六级翻译教学词汇，人工编写释义与例句，不引用任何未经授权的外部词典或真题。"
SOURCE_VERIFICATION_NOTE = "原创内容，无需外部核验。"


def _normalize(text: str) -> str:
    """小写 + 合并空白，用于查重与匹配答案。"""
    return " ".join(text.strip().lower().split())


@dataclass
class ImportResult:
    created: int = 0
    skipped: int = 0
    failed: int = 0
    messages: list[str] = field(default_factory=list)


def _get_or_create_source(session: Session) -> VocabularySource:
    source = session.scalar(
        select(VocabularySource).where(VocabularySource.name == SOURCE_NAME)
    )
    if source is not None:
        return source
    source = VocabularySource(
        kind=VocabularySourceKind.ORIGINAL,
        name=SOURCE_NAME,
        description=SOURCE_DESCRIPTION,
        verification_status=VerificationStatus.VERIFIED,
        verification_note=SOURCE_VERIFICATION_NOTE,
        authorization_status=AuthorizationStatus.AUTHORIZED,
        authorization_scope="公开（平台原创内容，平台自身拥有著作权）",
        authorization_note="平台原创教学词汇，可公开用于学习端展示。",
        is_active=True,
    )
    session.add(source)
    session.flush()
    return source


def _example_target_offsets(english_text: str, headword: str, target: str | None = None) -> tuple[int, int] | None:
    """在例句中定位目标词（大小写不敏感的首处匹配），返回码点偏移。

    `target` 是目标词在句中的实际形态（屈折形式），缺省时用 headword 原形。
    返回 None 表示找不到，调用方应按错误处理。
    """
    needle = (target or headword).lower()
    lower_text = english_text.lower()
    idx = lower_text.find(needle)
    if idx < 0:
        return None
    return idx, idx + len(needle)


def _build_item(spec: dict) -> tuple[VocabularyItem, list[VocabularyItemExample], list[str]]:
    """把内容字典转成 ORM 对象，返回 (条目, 例句列表, 错误列表)。"""
    errors: list[str] = []
    item_type = VocabularyItemType.WORD if spec["type"] == "word" else VocabularyItemType.PHRASE
    headword = spec["headword"]

    item = VocabularyItem(
        item_type=item_type,
        difficulty=VocabularyDifficulty(spec["difficulty"]),
        review_status=ContentReviewStatus.DRAFT,
        is_published=False,
        created_via=CreationMethod.MANUAL,
        sort_order=0,
    )

    examples: list[VocabularyItemExample] = []
    for order, ex in enumerate(spec["examples"]):
        offsets = _example_target_offsets(ex["en"], headword, ex.get("target"))
        if offsets is None:
            errors.append(f"例句中找不到目标词「{ex.get('target', headword)}」：{ex['en']}")
            continue
        start, end = offsets
        target_text = ex["en"][start:end]
        examples.append(
            VocabularyItemExample(
                english_text=ex["en"],
                chinese_text=ex["zh"],
                target_text=target_text,
                target_start=start,
                target_end=end,
                sort_order=order,
            )
        )

    return item, examples, errors


def import_items(session: Session, *, dry_run: bool = False) -> ImportResult:
    result = ImportResult()
    source = _get_or_create_source(session)

    # 已存在的 normalized 集合（词 + 词组分开）
    existing_vocab = {
        _normalize(n)
        for n in session.scalars(select(TranslationVocabulary.normalized)).all()
    }
    existing_phrase = {
        _normalize(n)
        for n in session.scalars(select(TranslationPhrase.normalized)).all()
    }

    for spec in VOCABULARY_ITEMS + VOCABULARY_EXTENSION:
        headword = spec["headword"]
        normalized = _normalize(headword)
        item_type = spec["type"]
        label = f"[{item_type}] {headword}"

        # 幂等：已存在则跳过
        if item_type == "word":
            if normalized in existing_vocab:
                result.skipped += 1
                result.messages.append(f"跳过（已存在）：{label}")
                continue
        else:
            if normalized in existing_phrase:
                result.skipped += 1
                result.messages.append(f"跳过（已存在）：{label}")
                continue

        item, examples, errors = _build_item(spec)
        if errors:
            result.failed += 1
            result.messages.extend(f"失败：{label} — {e}" for e in errors)
            continue

        # 组装子表
        if item_type == "word":
            vocab = TranslationVocabulary(
                headword=headword,
                normalized=normalized,
                phonetic_br=spec.get("phonetic_br"),
                phonetic_us=spec.get("phonetic_us"),
            )
            for order, sense in enumerate(spec["senses"]):
                vocab.senses.append(
                    TranslationVocabularySense(
                        part_of_speech=(
                            PartOfSpeech(sense["pos"]) if sense["pos"] else None
                        ),
                        meaning_cn=sense["meaning"],
                        usage_note=sense.get("usage"),
                        sort_order=order,
                    )
                )
            item.vocabulary = vocab
        else:
            phrase = TranslationPhrase(
                text=headword,
                normalized=normalized,
                phrase_type=PhraseType(spec["phrase_type"]),
            )
            for order, sense in enumerate(spec["senses"]):
                phrase.senses.append(
                    TranslationPhraseSense(
                        meaning_cn=sense["meaning"],
                        usage_note=sense.get("usage"),
                        sort_order=order,
                    )
                )
            item.phrase = phrase

        item.examples.extend(examples)

        if dry_run:
            result.created += 1
            result.messages.append(f"（dry-run）将导入：{label}")
            continue

        try:
            with session.begin_nested():
                session.add(item)
                session.flush()
                # 主题/级别/来源关联（需要 item.id，flush 后才有）
                for topic in spec["topics"]:
                    session.add(
                        VocabularyItemTopic(item_id=item.id, topic=VocabularyTopic(topic))
                    )
                for exam in spec["exam_types"]:
                    session.add(
                        VocabularyItemExamType(item_id=item.id, exam_type=ExamType(exam))
                    )
                session.add(
                    VocabularyItemSource(item_id=item.id, source_id=source.id, is_primary=True)
                )
        except Exception as exc:  # noqa: BLE001 - 逐条隔离错误
            result.failed += 1
            result.messages.append(f"失败：{label} — {exc}")
            continue

        result.created += 1
        result.messages.append(f"导入：{label}")
        if item_type == "word":
            existing_vocab.add(normalized)
        else:
            existing_phrase.add(normalized)

    if not dry_run:
        session.commit()
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="导入首批 50 个原创教学词汇（草稿，不发布）")
    parser.add_argument("--dry-run", action="store_true", help="只校验不落库")
    parser.add_argument("--report", action="store_true", help="打印逐条结果")
    args = parser.parse_args()

    with SessionLocal() as session:
        result = import_items(session, dry_run=args.dry_run)

    print("=" * 64)
    total = len(VOCABULARY_ITEMS) + len(VOCABULARY_EXTENSION)
    print(f"共处理 {total} 条：新增 {result.created}，跳过 {result.skipped}，失败 {result.failed}")
    if args.report:
        for msg in result.messages:
            print(f"  {msg}")

    if result.failed:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
