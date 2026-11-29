"""清洗 409 条文章标注：分类、去重、识别残缺与待审核项。

本脚本**只读**分析 `article_annotations`，不修改、不删除任何原始标注，
不写入词汇库。它产出的分类清单与待审核清单用于阶段八的人工决策，
正式导入由 `import_vocabulary.py` 另做。

用法::

    python -m scripts.clean_annotations            # 打印分类统计
    python -m scripts.clean_annotations --report   # 额外输出待审核明细

分类口径（与设计文档 4.7 一致）：
- word              单个单词，可独立构成学习条目
- phrase            多词表达，可独立构成学习条目
- fixed_expression  多词固定搭配（可进一步归入词组库的 fixed_expression 类型）
- sentence_pattern  句型 / 句式标注，不进词汇库，保留在学习中心
- fragment          残缺（只有片段、无完整释义等），不适合进库
- uncertain         暂不确定，待人工审核
"""

from __future__ import annotations

import argparse
import logging
from collections import Counter, defaultdict

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models.article import ArticleAnnotation, AnnotationType

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger("clean_annotations")

# 自由文本词性 → 标准词性映射（用于归一化统计，不修改原数据）
POS_MAP = {
    "n.": "n",
    "名词": "n",
    "名词短语": "noun_phrase",
    "名词性短语": "noun_phrase",
    "v.": "v",
    "动词": "v",
    "动词短语": "verb_phrase",
    "adj.": "adj",
    "形容词短语": "adj_phrase",
    "adv.": "adv",
    "副词短语": "adv_phrase",
    "prep.": "prep",
    "介词短语": "prep_phrase",
    "句型": "sentence_pattern",
    "固定搭配": "fixed_expression",
    "固定结构": "fixed_expression",
    "分词短语": "participle_phrase",
    "过去分词短语": "participle_phrase",
    "动名词短语": "gerund_phrase",
    "v.-ing": "v-ing",
    "v.（过去分词）": "v-ed",
    "连接短语": "connective_phrase",
    "关联结构": "connective_phrase",
}


def _is_single_word(text: str) -> bool:
    return " " not in text.strip()


def classify(annotation: ArticleAnnotation) -> str:
    """把一条标注归到清洗分类。"""
    text = (annotation.english_text or "").strip()
    pos = (annotation.part_of_speech or "").strip()
    meaning = (annotation.meaning or "").strip()

    if annotation.annotation_type is AnnotationType.SENTENCE_PATTERN:
        return "sentence_pattern"
    if not text:
        return "fragment"
    if not meaning:
        return "fragment"
    if pos in ("句型", "固定结构", "连接短语", "关联结构"):
        return "sentence_pattern" if "句" in pos else "fixed_expression"
    if pos == "固定搭配":
        return "fixed_expression"
    if _is_single_word(text):
        return "word"
    # 多词表达：有"短语"字样或明显是词组的，归 phrase；含固定搭配字样的归 fixed_expression
    if "搭配" in pos or "固定" in pos:
        return "fixed_expression"
    return "phrase"


def main() -> int:
    parser = argparse.ArgumentParser(description="清洗 409 条文章标注（只读）")
    parser.add_argument("--report", action="store_true", help="输出待审核与残缺明细")
    args = parser.parse_args()

    with SessionLocal() as session:
        annotations = list(session.scalars(select(ArticleAnnotation)).all())

    total = len(annotations)
    classes: Counter[str] = Counter()
    by_class: dict[str, list[ArticleAnnotation]] = defaultdict(list)
    for ann in annotations:
        cls = classify(ann)
        classes[cls] += 1
        by_class[cls].append(ann)

    # 去重统计：按归一化后的英文（小写、合并空格）聚合
    normalized_groups: dict[str, list[ArticleAnnotation]] = defaultdict(list)
    for ann in annotations:
        key = " ".join((ann.english_text or "").strip().lower().split())
        if key:
            normalized_groups[key].append(ann)

    duplicates = {k: v for k, v in normalized_groups.items() if len(v) > 1}
    duplicate_annotations = sum(len(v) for v in duplicates.values())

    print("=" * 64)
    print(f"原始标注总数：{total}")
    print(f"其中可归一化去重的表达：{len(duplicates)} 组，涉及 {duplicate_annotations} 条标注")
    print()
    print("分类统计：")
    for cls in ("word", "phrase", "fixed_expression", "sentence_pattern", "fragment", "uncertain"):
        print(f"  {cls:<20} {classes.get(cls, 0)}")
    print()
    print("拟导入（word + phrase + fixed_expression，去重后）：")
    importable = (
        classes.get("word", 0)
        + classes.get("phrase", 0)
        + classes.get("fixed_expression", 0)
    )
    # 去重后的唯一表达数（粗略：word/phrase/fixed 唯一 normalized 数）
    unique_importable = len(
        {
            k
            for k, v in normalized_groups.items()
            if classify(v[0]) in ("word", "phrase", "fixed_expression")
        }
    )
    print(f"  去重前 {importable} 条 → 去重后约 {unique_importable} 个唯一表达")
    print(f"  待审核（fragment + sentence_pattern 外的存疑项）：{classes.get('fragment', 0)}")
    print()

    if args.report:
        print("待审核 / 残缺明细（部分示例）：")
        shown = 0
        for ann in by_class.get("fragment", []):
            if shown >= 60:
                print("  ...（其余略）")
                break
            print(
                f"  - id={ann.id} [{ann.part_of_speech or '无词性'}] "
                f"en={ann.english_text!r} 释义={ann.meaning!r}"
            )
            shown += 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
