"""导入私人练习材料（用户自行提供、未核验、未获权利人授权的真题）。

用法::

    python -m scripts.import_private_questions --file data/private/private_exam_materials.json
    python -m scripts.import_private_questions --file data/private/private_exam_materials.json --dry-run

与 `import_questions.py` 的区别
------------------------------
通用导入脚本允许调用方自行指定核验与授权状态，因此可以被误用来把第三方材料
标成「已核验 + 已授权」后发布上线。这个脚本把四个状态**硬编码**：

    source_type                     = past_exam
    verification_status             = pending
    authorization_status            = internal_only
    is_published                    = false
    reference_translation_authorized = false

调用方无法通过参数覆盖它们。要发布这批题，只能先把证据补齐、改公开导入流程，
而不是在这里加一个开关。

数据文件本身也不进版本库（`backend/data/private/` 已写入 .gitignore）。
"""

from __future__ import annotations

import argparse
import json
import logging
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
logger = logging.getLogger("import_private_questions")

# 所有条目共用的固定来源说明。写进库是为了让「这批题是什么、为什么不能发布」
# 跟着数据走，而不是只存在于某个人的记忆里。
SOURCE_NAME = "小红书 @雨来讲英语 整理（用户自行取得，非官方发布）"
SOURCE_DESCRIPTION = (
    "第三方整理的四六级翻译练习材料，由用户向整理者请求后获得。"
    "整理者非考试题目著作权人，其同意不覆盖题目原文的公开发布权；"
    "年份批次由整理者标注，未经官方核验。仅用于提交者本人练习，不对外传播。"
)
AUTHORIZATION_NOTE = (
    "internal_only：提交者称已取得整理者同意，但整理者无权授权题目原文的公开传播。"
    "因此不发布、不进入公开题库，仅在私人材料入口可见。"
)
VERIFICATION_NOTE = "待核验：年份批次仅为整理者标注，无任何可独立比对的官方材料。"


class PrivateItem(BaseModel):
    """私人材料的字段约束。核验/授权/发布状态不在此处，由脚本强制。"""

    model_config = ConfigDict(extra="forbid")

    slug: str = Field(min_length=3, max_length=120)
    title: str = Field(min_length=2, max_length=200)
    exam_year: int
    exam_session: str = Field(min_length=2, max_length=40)
    set_no: int | None = None
    topic: QuestionTopic
    difficulty: QuestionDifficulty
    chinese_text: str = Field(min_length=10)
    reference_translation: str | None = None


def load_items(path: Path) -> list[dict]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(raw, dict):
        raw = raw.get("questions", [])
    if not isinstance(raw, list):
        raise SystemExit("文件格式错误：顶层应为数组，或包含 questions 数组的对象")
    return raw


def _normalized(text: str) -> str:
    return "".join(text.split())


def import_items(
    session: Session, items: list[PrivateItem], *, dry_run: bool = False
) -> tuple[list[str], list[str], list[str]]:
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
            exam_type=ExamType.CET4,
            source_type=QuestionSourceType.PAST_EXAM,
            exam_year=item.exam_year,
            exam_session=item.exam_session,
            topic=item.topic,
            difficulty=item.difficulty,
            chinese_text=item.chinese_text,
            reference_translation=item.reference_translation,
            # 译文存在库里，但不下发。授权状态与原文授权独立，这里两个都卡住。
            reference_translation_authorized=False,
            source_name=SOURCE_NAME,
            source_url=None,
            source_description=SOURCE_DESCRIPTION,
            verification_status=VerificationStatus.PENDING,
            verification_note=VERIFICATION_NOTE,
            authorization_status=AuthorizationStatus.INTERNAL_ONLY,
            authorization_note=AUTHORIZATION_NOTE,
            is_published=False,
            created_at=now,
            updated_at=now,
        )

        if dry_run:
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
    parser = argparse.ArgumentParser(description="导入私人练习材料（不发布）")
    parser.add_argument("--file", required=True, type=Path, help="JSON 文件路径")
    parser.add_argument("--dry-run", action="store_true", help="只校验不落库")
    args = parser.parse_args()

    if not args.file.exists():
        raise SystemExit(f"文件不存在：{args.file}")

    raw_items = load_items(args.file)
    if not raw_items:
        logger.info("文件里没有题目（%s），未做任何改动", args.file)
        return 0

    parsed: list[PrivateItem] = []
    invalid: list[str] = []
    for index, raw in enumerate(raw_items):
        try:
            parsed.append(PrivateItem.model_validate(raw))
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

    if failed or invalid:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
