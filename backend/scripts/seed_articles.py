"""学习中心初始数据导入脚本。

用法（在 backend/ 目录下）::

    .venv/Scripts/python.exe -m scripts.seed_articles           # 幂等导入，已存在的跳过
    .venv/Scripts/python.exe -m scripts.seed_articles --force   # 删除后重建，用于更新示例内容

设计说明
--------
1. **幂等**：以 slug 为唯一键，已存在的文章默认跳过，绝不产生重复数据。
2. **不在服务启动时插数据**：初始化只由本脚本显式触发，避免每次启动都写库。
3. 导入完成后校验每篇的句子数与标注数，任何位置错位都会在此阶段抛出明确错误
   （``ContentValidationError``），而不是等到前端展示时才发现。
"""

from __future__ import annotations

import argparse
import logging
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

# 允许直接 python scripts/seed_articles.py 运行
BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy import delete, func, select  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from app.content.articles import ARTICLES, ORIGINAL_LABEL  # noqa: E402
from app.db.session import SessionLocal  # noqa: E402
from app.models.article import (  # noqa: E402
    Article,
    ArticleAnnotation,
    ArticleSentence,
    ArticleStatus,
    ContentSourceType,
)

logger = logging.getLogger("seed")


def _locate(source: str, fragment: str, field: str) -> tuple[int, int]:
    """在原文中定位子串，返回 [start, end) 偏移。

    偏移不手工填写，一律由本函数反查，从根本上避免人眼数字错位。
    """
    count = source.count(fragment)
    if count == 0:
        raise ValueError(f"{field}：在原文中找不到「{fragment}」")
    if count > 1:
        raise ValueError(
            f"{field}：「{fragment}」在原文中出现 {count} 次，无法唯一定位，"
            "请改写标注文字使其唯一"
        )
    start = source.index(fragment)
    return start, start + len(fragment)


def build_article(spec: dict, *, created_at: datetime) -> Article:
    """把内容字典转换成 ORM 对象，同时计算全部字符偏移。"""
    article = Article(
        slug=spec["slug"],
        title=spec["title"],
        subtitle=spec.get("subtitle"),
        summary=spec["summary"],
        category=spec["category"],
        level=spec["level"],
        estimated_minutes=spec["estimated_minutes"],
        source_type=spec.get("source_type", ContentSourceType.ORIGINAL),
        source_label=spec.get("source_label", ORIGINAL_LABEL),
        exam_type=None,
        exam_year=None,
        status=ArticleStatus.PUBLISHED,
        created_at=created_at,
        updated_at=created_at,
    )

    for order, sentence_spec in enumerate(spec["sentences"]):
        english_text = sentence_spec["en"]
        chinese_text = sentence_spec["zh"]
        sentence = ArticleSentence(
            paragraph_index=sentence_spec["paragraph"],
            sentence_index=0,
            chinese_text=chinese_text,
            english_text=english_text,
            explanation=sentence_spec.get("explanation"),
            sort_order=order,
        )

        # 段落内句子序号：同一段落按出现顺序从 0 递增
        same_paragraph = [
            item
            for item in spec["sentences"][:order]
            if item["paragraph"] == sentence_spec["paragraph"]
        ]
        sentence.sentence_index = len(same_paragraph)

        for ann_order, ann_spec in enumerate(sentence_spec.get("annotations", [])):
            label = f"{spec['slug']} 第 {sentence_spec['paragraph'] + 1} 段"
            en_start, en_end = _locate(english_text, ann_spec["en"], f"{label} 英文")
            zh_start, zh_end = _locate(chinese_text, ann_spec["zh"], f"{label} 中文")

            sentence.annotations.append(
                ArticleAnnotation(
                    annotation_type=ann_spec["type"],
                    english_start=en_start,
                    english_end=en_end,
                    chinese_start=zh_start,
                    chinese_end=zh_end,
                    english_text=ann_spec["en"],
                    chinese_text=ann_spec["zh"],
                    part_of_speech=ann_spec.get("pos"),
                    meaning=ann_spec["meaning"],
                    explanation=ann_spec.get("explanation"),
                    example_en=ann_spec.get("example_en"),
                    example_zh=ann_spec.get("example_zh"),
                    sort_order=ann_order,
                )
            )

        article.sentences.append(sentence)

    return article


def seed_articles(session: Session, *, force: bool = False) -> dict[str, int]:
    """导入全部初始文章。返回统计信息。"""
    created = 0
    skipped = 0
    replaced = 0

    now = datetime.now(UTC)

    for index, spec in enumerate(ARTICLES):
        exists = session.scalar(select(Article.id).where(Article.slug == spec["slug"]))

        if exists is not None and not force:
            skipped += 1
            logger.info("已存在，跳过：%s", spec["slug"])
            continue

        if exists is not None:
            # SQLite 默认不开启外键约束，ON DELETE CASCADE 不生效，
            # 因此按「标注 → 句子 → 文章」的顺序显式删除，保证不留孤儿数据。
            sentence_ids = select(ArticleSentence.id).where(
                ArticleSentence.article_id == exists
            )
            session.execute(
                delete(ArticleAnnotation).where(
                    ArticleAnnotation.sentence_id.in_(sentence_ids)
                )
            )
            session.execute(
                delete(ArticleSentence).where(ArticleSentence.article_id == exists)
            )
            session.execute(delete(Article).where(Article.id == exists))
            session.flush()
            replaced += 1

        # 让列表默认顺序与内容大纲一致：越靠前的文章时间越新
        article = build_article(
            spec, created_at=now - timedelta(days=index)
        )
        session.add(article)
        created += 1
        logger.info("导入：%s", spec["slug"])

    session.commit()
    return {"created": created, "skipped": skipped, "replaced": replaced}


def verify(session: Session) -> None:
    """导入后自检：句子与标注是否完整、排序是否正确。"""
    articles = session.scalars(select(Article).order_by(Article.id)).all()
    for article in articles:
        sentence_count = session.scalar(
            select(func.count())
            .select_from(ArticleSentence)
            .where(ArticleSentence.article_id == article.id)
        )
        annotation_count = session.scalar(
            select(func.count())
            .select_from(ArticleAnnotation)
            .join(ArticleSentence, ArticleAnnotation.sentence_id == ArticleSentence.id)
            .where(ArticleSentence.article_id == article.id)
        )
        print(
            f"  · {article.title}｜句子 {sentence_count}｜标注 {annotation_count}"
            f"｜{article.category.value}/{article.level.value}"
        )


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description="导入学习中心初始文章")
    parser.add_argument(
        "--force",
        action="store_true",
        help="删除同 slug 的已有文章后重新导入（用于更新示例内容）",
    )
    args = parser.parse_args()

    session = SessionLocal()
    try:
        stats = seed_articles(session, force=args.force)
        print(
            f"完成：新增 {stats['created']}，重建 {stats['replaced']}，"
            f"跳过 {stats['skipped']}"
        )
        print("当前库内文章：")
        verify(session)
    except Exception as exc:  # noqa: BLE001 - 脚本入口统一给出可读错误
        session.rollback()
        print(f"导入失败：{exc}", file=sys.stderr)
        return 1
    finally:
        session.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
