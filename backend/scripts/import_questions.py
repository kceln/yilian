"""批量导入翻译题目（主要用于历年真题与教材配套练习）。

用法::

    python -m scripts.import_questions --file data/past_exam_import_template.json --dry-run
    python -m scripts.import_questions --file my_questions.json

设计原则
--------
1. **不让坏数据进库**：逐条写入 savepoint，某条不合规只回滚这一条，
   其余条目继续处理，最后打印「成功 / 跳过 / 失败」清单。
2. **不编造**：脚本不提供任何「自动补年份」的开关。真题缺年份、缺批次、
   缺核验依据，一律判为不合规——宁可导入失败，也不让假的真题上线。
3. **可重复执行**：以 slug 为唯一键；同一中文原文重复出现也会被识别为重复题。

模板见 data/past_exam_import_template.json，字段含义见 docs/practice.md。
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from datetime import UTC, datetime
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models.practice import (
    AuthorizationStatus,
    ExamType,
    QuestionDifficulty,
    QuestionSourceType,
    QuestionTopic,
    TranslationQuestion,
    VerificationStatus,
)
from app.services.content_validation import ContentValidationError

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger("import_questions")


class ImportItem(BaseModel):
    """导入条目的字段约束。业务规则（年份/批次/核验）由写入期校验把关。"""

    model_config = ConfigDict(extra="forbid")

    slug: str = Field(min_length=3, max_length=120)
    title: str = Field(min_length=2, max_length=200)
    exam_type: ExamType
    source_type: QuestionSourceType
    exam_year: int | None = None
    exam_session: str | None = None
    topic: QuestionTopic
    difficulty: QuestionDifficulty
    chinese_text: str = Field(min_length=10)
    reference_translation: str | None = None
    reference_translation_authorized: bool = False
    source_name: str = Field(min_length=2, max_length=200)
    source_url: str | None = None
    source_description: str = Field(min_length=5)
    verification_status: VerificationStatus = VerificationStatus.PENDING
    verification_note: str | None = None
    authorization_status: AuthorizationStatus = AuthorizationStatus.PENDING
    authorization_note: str | None = None
    is_published: bool = False


def load_items(path: Path) -> list[dict]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(raw, dict):
        raw = raw.get("questions", [])
    if not isinstance(raw, list):
        raise SystemExit("文件格式错误：顶层应为数组，或包含 questions 数组的对象")
    return raw


def _normalized(text: str) -> str:
    """去掉所有空白后比较，避免只差换行 / 空格被判成两道题。"""
    return "".join(text.split())


def import_items(
    session: Session, items: list[ImportItem], *, dry_run: bool = False
) -> tuple[list[str], list[str], list[str]]:
    """返回 (成功, 跳过, 失败) 三个清单。"""
    ok: list[str] = []
    skipped: list[str] = []
    failed: list[str] = []
    now = datetime.now(UTC)

    existing_slugs = set(session.scalars(select(TranslationQuestion.slug)).all())
    existing_texts = {
        _normalized(text)
        for text in session.scalars(select(TranslationQuestion.chinese_text)).all()
    }

    for item in items:
        if item.slug in existing_slugs:
            skipped.append(f"{item.slug}：slug 已存在")
            continue
        if _normalized(item.chinese_text) in existing_texts:
            skipped.append(f"{item.slug}：中文原文与库中已有题目重复")
            continue

        question = TranslationQuestion(
            slug=item.slug,
            title=item.title,
            exam_type=item.exam_type,
            source_type=item.source_type,
            exam_year=item.exam_year,
            exam_session=item.exam_session,
            topic=item.topic,
            difficulty=item.difficulty,
            chinese_text=item.chinese_text,
            reference_translation=item.reference_translation,
            reference_translation_authorized=item.reference_translation_authorized,
            source_name=item.source_name,
            source_url=item.source_url,
            source_description=item.source_description,
            verification_status=item.verification_status,
            verification_note=item.verification_note,
            authorization_status=item.authorization_status,
            authorization_note=item.authorization_note,
            is_published=item.is_published,
            created_at=now,
            updated_at=now,
        )

        if dry_run:
            # 试运行也要过一遍写入期校验，否则「dry-run 通过、正式导入失败」毫无意义
            try:
                session.add(question)
                session.flush()
            except ContentValidationError as exc:
                session.rollback()
                failed.append(f"{item.slug}：{exc}")
                continue
            session.rollback()
            ok.append(item.slug)
            continue

        try:
            with session.begin_nested():
                session.add(question)
        except ContentValidationError as exc:
            failed.append(f"{item.slug}：{exc}")
            continue
        ok.append(item.slug)
        existing_slugs.add(item.slug)
        existing_texts.add(_normalized(item.chinese_text))

    if not dry_run:
        session.commit()
    return ok, skipped, failed


def main() -> int:
    parser = argparse.ArgumentParser(description="批量导入翻译题目")
    parser.add_argument("--file", required=True, type=Path, help="JSON 文件路径")
    parser.add_argument(
        "--dry-run", action="store_true", help="只校验不落库，用于导入前自查"
    )
    args = parser.parse_args()

    if not args.file.exists():
        raise SystemExit(f"文件不存在：{args.file}")

    raw_items = load_items(args.file)
    if not raw_items:
        logger.info("文件里没有题目（%s），未做任何改动", args.file)
        return 0

    parsed: list[ImportItem] = []
    invalid: list[str] = []
    for index, raw in enumerate(raw_items):
        try:
            parsed.append(ImportItem.model_validate(raw))
        except ValidationError as exc:
            first = exc.errors()[0]
            invalid.append(
                f"第 {index + 1} 条：{'.'.join(str(p) for p in first['loc'])} {first['msg']}"
            )

    with SessionLocal() as session:
        ok, skipped, failed = import_items(session, parsed, dry_run=args.dry_run)

    print("=" * 60)
    print(f"读取 {len(raw_items)} 条，字段合规 {len(parsed)} 条")
    for label, rows in (
        ("将导入" if args.dry_run else "已导入", ok),
        ("跳过", skipped),
        ("失败", failed + invalid),
    ):
        print(f"\n[{label}] {len(rows)} 条")
        for row in rows:
            print(f"  - {row}")
    print("=" * 60)
    if args.dry_run:
        print("这是试运行，数据库没有发生任何变化。")

    return 1 if (failed or invalid) else 0


if __name__ == "__main__":
    sys.exit(main())
