"""教材配套素材导入脚本（《中国文化概况》）。

用法（在 backend/ 目录下）::

    .venv/Scripts/python.exe -m scripts.import_textbook            # 幂等导入，已存在的跳过
    .venv/Scripts/python.exe -m scripts.import_textbook --force    # 删除后重建

与 scripts/seed_articles.py 的关系
---------------------------------
直接复用其中的 ``build_article()`` 与 ``_locate()``：字符偏移一律通过子串反查得到，
不手工填写数字；写入前由 ``before_flush`` 钩子做整体校验（越界、切片不一致、
同句同语言区间重叠），有任何错位都会在提交前抛错。

幂等策略
--------
以 slug 为唯一键。教材内容会随逐章转录不断补充，因此 ``--force`` 常用于
「某篇正文修订后重新入库」，只影响本文列出的 slug，不会动平台原创文章。
"""

from __future__ import annotations

import argparse
import logging
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy import delete, func, select  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from app.content.textbook import TEXTBOOK_ARTICLES  # noqa: E402
from app.db.session import SessionLocal  # noqa: E402
from app.models.article import (  # noqa: E402
    Article,
    ArticleAnnotation,
    ArticleSentence,
)
from scripts.seed_articles import build_article  # noqa: E402

logger = logging.getLogger("import_textbook")


def _purge(session: Session, article_id: int) -> None:
    """按「标注 → 句子 → 文章」顺序删除，避免 SQLite 下留下孤儿数据。"""
    sentence_ids = select(ArticleSentence.id).where(
        ArticleSentence.article_id == article_id
    )
    session.execute(
        delete(ArticleAnnotation).where(
            ArticleAnnotation.sentence_id.in_(sentence_ids)
        )
    )
    session.execute(
        delete(ArticleSentence).where(ArticleSentence.article_id == article_id)
    )
    session.execute(delete(Article).where(Article.id == article_id))
    session.flush()


def import_textbook(session: Session, *, force: bool = False) -> dict[str, int]:
    created = 0
    skipped = 0
    replaced = 0
    now = datetime.now(UTC)

    for index, spec in enumerate(TEXTBOOK_ARTICLES):
        existing_id = session.scalar(select(Article.id).where(Article.slug == spec["slug"]))

        if existing_id is not None and not force:
            skipped += 1
            logger.info("已存在，跳过：%s", spec["slug"])
            continue

        if existing_id is not None:
            _purge(session, existing_id)
            replaced += 1

        # 间隔 1 秒，保证列表默认顺序与教材章节顺序一致（越靠前越新）
        session.add(build_article(spec, created_at=now - timedelta(seconds=index)))
        session.flush()
        created += 1
        logger.info("导入：%s", spec["slug"])

    session.commit()
    return {"created": created, "skipped": skipped, "replaced": replaced}


def verify(session: Session) -> None:
    """逐篇打印句子数与标注数，便于肉眼确认导入结果。"""
    for spec in TEXTBOOK_ARTICLES:
        article = session.scalar(select(Article).where(Article.slug == spec["slug"]))
        if article is None:
            print(f"  · {spec['slug']}｜未入库")
            continue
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
            f"｜{article.source_type.value}"
        )


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description="导入教材配套素材")
    parser.add_argument(
        "--force",
        action="store_true",
        help="删除同 slug 的已有文章后重新导入（用于正文修订后更新）",
    )
    args = parser.parse_args()

    session = SessionLocal()
    try:
        stats = import_textbook(session, force=args.force)
        print(
            f"完成：新增 {stats['created']}，重建 {stats['replaced']}，"
            f"跳过 {stats['skipped']}"
        )
        print("教材素材当前状态：")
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
