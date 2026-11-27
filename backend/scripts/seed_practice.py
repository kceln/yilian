"""导入平台原创模拟题。

用法::

    python -m scripts.seed_practice            # 幂等导入（已存在则跳过）
    python -m scripts.seed_practice --force    # 重建本文涉及的题目（会连带删除其练习记录）

为什么单独一个脚本而不是并入 seed_articles：题库与文章是两套内容，
分开导入可以只重跑其中一套，也不会互相影响。
"""

from __future__ import annotations

import argparse
import logging
import sys
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.content.practice_mock import MOCK_QUESTIONS
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.models.practice import (
    AuthorizationStatus,
    QuestionSourceType,
    TranslationQuestion,
    VerificationStatus,
)

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger("seed_practice")


def build_question(spec: dict, *, created_at: datetime | None = None) -> TranslationQuestion:
    """把内容字典转成 ORM 对象。来源 / 授权字段按「平台原创」统一赋值。"""
    question = TranslationQuestion(
        slug=spec["slug"],
        title=spec["title"],
        exam_type=spec["exam_type"],
        source_type=QuestionSourceType.MOCK,
        # 原创模拟题绝不填写年份与批次，否则会被误读成真题
        exam_year=None,
        exam_session=None,
        topic=spec["topic"],
        difficulty=spec["difficulty"],
        chinese_text=spec["chinese_text"],
        reference_translation=spec["reference_translation"],
        reference_translation_authorized=True,
        source_name=spec["source_name"],
        source_url=None,
        source_description=spec["source_description"],
        verification_status=VerificationStatus.VERIFIED,
        verification_note=spec["verification_note"],
        authorization_status=AuthorizationStatus.AUTHORIZED,
        authorization_note=spec["authorization_note"],
        is_published=True,
    )
    if created_at is not None:
        question.created_at = created_at
        question.updated_at = created_at
    return question


def seed_practice(session: Session, *, force: bool = False) -> tuple[int, int, int]:
    """返回 (新增, 重建, 跳过)。"""
    created = replaced = skipped = 0
    now = datetime.now(UTC)

    for spec in MOCK_QUESTIONS:
        existing = session.scalar(
            select(TranslationQuestion).where(TranslationQuestion.slug == spec["slug"])
        )
        if existing is not None:
            if not force:
                skipped += 1
                logger.info("已存在，跳过：%s", spec["slug"])
                continue
            session.delete(existing)
            session.flush()
            replaced += 1

        session.add(build_question(spec, created_at=now))
        created += 1

    session.commit()
    return created, replaced, skipped


def main() -> int:
    parser = argparse.ArgumentParser(description="导入平台原创模拟题")
    parser.add_argument(
        "--force",
        action="store_true",
        help="删除并重建脚本中列出的题目（其练习记录会被级联删除）",
    )
    args = parser.parse_args()

    Base.metadata.create_all(engine)
    with SessionLocal() as session:
        created, replaced, skipped = seed_practice(session, force=args.force)

    logger.info(
        "完成：新增 %d 篇，重建 %d 篇，跳过 %d 篇", created, replaced, skipped
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
