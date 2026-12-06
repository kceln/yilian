"""导出可公开的真题专项练习静态数据。

只导出「平台原创模拟题」（mock + authorized + is_published + verified），
这些题目由 practice_mock.py 原创编写、版权归平台、可公开展示。

33 道 internal_only 个人真题材料**不导出**（保持范围限制，不自动发布到公开网站）。

产出：frontend/src/data/practiceQuestions.json
"""
import json
import sqlite3
from pathlib import Path

DB = Path(__file__).parent / "yilian_cet.db"
OUT = (
    Path(__file__).parent.parent
    / "frontend"
    / "src"
    / "data"
    / "practiceQuestions.json"
)


def main() -> None:
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    # 只导出平台原创、已授权、已发布、已核验的模拟题
    cur.execute(
        """
        SELECT id, slug, title, exam_type, source_type, exam_year, exam_session,
               topic, difficulty, chinese_text, reference_translation,
               reference_translation_authorized, source_name
        FROM translation_questions
        WHERE source_type = 'mock'
          AND authorization_status = 'authorized'
          AND is_published = 1
          AND verification_status = 'verified'
        ORDER BY id
        """
    )
    cols = [
        "id", "slug", "title", "exam_type", "source_type", "exam_year",
        "exam_session", "topic", "difficulty", "chinese_text",
        "reference_translation", "reference_translation_authorized",
        "source_name",
    ]
    rows = [dict(zip(cols, r)) for r in cur.fetchall()]
    conn.close()

    payload = {
        "schemaVersion": 1,
        "source": "译练 CET 平台原创模拟题（可公开）",
        "note": (
            "仅含平台原创模拟题；33 道 internal_only 个人真题材料保持范围限制，"
            "未导出、不自动发布。"
        ),
        "questions": rows,
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"已导出 {len(rows)} 道原创模拟题 → {OUT}")


if __name__ == "__main__":
    main()
