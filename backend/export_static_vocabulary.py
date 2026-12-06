#!/usr/bin/env python3
"""导出已发布的词汇内容为纯前端静态 JSON。

只导出「已审核（approved）+ 已发布（is_published=1）」的条目，且只包含
线上必需字段（词条、释义、例句、主题、考试级别、常见搭配），不含来源
登记、审核状态等敏感字段。

输出：frontend/src/data/vocabulary.json
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "yilian_cet.db"
OUT_PATH = (
    Path(__file__).resolve().parent.parent
    / "frontend"
    / "src"
    / "data"
    / "vocabulary.json"
)


def load_items(cur: sqlite3.Cursor) -> list[dict]:
    cur.execute(
        """
        SELECT id, item_type, difficulty, sort_order
        FROM vocabulary_items
        WHERE is_published = 1 AND review_status = 'approved'
        ORDER BY item_type, sort_order, id
        """
    )
    return [
        {
            "id": r[0],
            "item_type": r[1],
            "difficulty": r[2],
            "sort_order": r[3],
        }
        for r in cur.fetchall()
    ]


def load_words(cur: sqlite3.Cursor) -> dict[int, dict]:
    cur.execute(
        "SELECT id, headword, normalized, phonetic_br, phonetic_us FROM translation_vocabularies"
    )
    return {
        r[0]: {
            "headword": r[1],
            "phonetic_br": r[3],
            "phonetic_us": r[4],
        }
        for r in cur.fetchall()
    }


def load_phrases(cur: sqlite3.Cursor) -> dict[int, dict]:
    cur.execute("SELECT id, text, phrase_type FROM translation_phrases")
    return {
        r[0]: {"text": r[1], "phrase_type": r[2]}
        for r in cur.fetchall()
    }


def load_word_senses(cur: sqlite3.Cursor) -> dict[int, list[dict]]:
    cur.execute(
        """
        SELECT vocabulary_id, part_of_speech, meaning_cn, usage_note
        FROM translation_vocabulary_senses
        ORDER BY vocabulary_id, sort_order
        """
    )
    result: dict[int, list[dict]] = {}
    for vocab_id, pos, meaning, note in cur.fetchall():
        result.setdefault(vocab_id, []).append(
            {"partOfSpeech": pos, "meaningCn": meaning, "usageNote": note}
        )
    return result


def load_phrase_senses(cur: sqlite3.Cursor) -> dict[int, list[dict]]:
    cur.execute(
        """
        SELECT phrase_id, meaning_cn, usage_note
        FROM translation_phrase_senses
        ORDER BY phrase_id, sort_order
        """
    )
    result: dict[int, list[dict]] = {}
    for phrase_id, meaning, note in cur.fetchall():
        result.setdefault(phrase_id, []).append(
            {"partOfSpeech": None, "meaningCn": meaning, "usageNote": note}
        )
    return result


def load_examples(cur: sqlite3.Cursor) -> dict[int, list[dict]]:
    cur.execute(
        """
        SELECT item_id, english_text, chinese_text, target_text, target_start, target_end
        FROM vocabulary_item_examples
        ORDER BY item_id, sort_order
        """
    )
    result: dict[int, list[dict]] = {}
    for item_id, en, zh, target, start, end in cur.fetchall():
        result.setdefault(item_id, []).append(
            {
                "englishText": en,
                "chineseText": zh,
                "targetText": target,
                "targetStart": start,
                "targetEnd": end,
            }
        )
    return result


def load_topics(cur: sqlite3.Cursor) -> dict[int, list[str]]:
    cur.execute("SELECT item_id, topic FROM vocabulary_item_topics ORDER BY item_id")
    result: dict[int, list[str]] = {}
    for item_id, topic in cur.fetchall():
        result.setdefault(item_id, []).append(topic)
    return result


def load_exam_types(cur: sqlite3.Cursor) -> dict[int, list[str]]:
    cur.execute("SELECT item_id, exam_type FROM vocabulary_item_exam_types ORDER BY item_id")
    result: dict[int, list[str]] = {}
    for item_id, exam_type in cur.fetchall():
        result.setdefault(item_id, []).append(exam_type)
    return result


def load_phrase_heads(cur: sqlite3.Cursor) -> dict[int, list[int]]:
    """单词 id → 参与构成的词组 id 列表（常见搭配反查）。"""
    cur.execute(
        "SELECT vocabulary_id, phrase_id FROM translation_phrase_heads ORDER BY vocabulary_id, sort_order"
    )
    result: dict[int, list[int]] = {}
    for vocab_id, phrase_id in cur.fetchall():
        result.setdefault(vocab_id, []).append(phrase_id)
    return result


def main() -> None:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    items = load_items(cur)
    words = load_words(cur)
    phrases = load_phrases(cur)
    word_senses = load_word_senses(cur)
    phrase_senses = load_phrase_senses(cur)
    examples = load_examples(cur)
    topics = load_topics(cur)
    exam_types = load_exam_types(cur)
    phrase_heads = load_phrase_heads(cur)

    out: list[dict] = []
    for item in items:
        iid = item["id"]
        if item["item_type"] == "word":
            w = words.get(iid, {})
            display = w.get("headword", "")
            senses = word_senses.get(iid, [])
            phonetic_br = w.get("phonetic_br")
            phonetic_us = w.get("phonetic_us")
            collocation_ids = phrase_heads.get(iid, [])
        else:
            p = phrases.get(iid, {})
            display = p.get("text", "")
            senses = phrase_senses.get(iid, [])
            phonetic_br = None
            phonetic_us = None
            collocation_ids = []

        out.append(
            {
                "id": iid,
                "itemType": item["item_type"],
                "displayText": display,
                "phoneticBr": phonetic_br,
                "phoneticUs": phonetic_us,
                "difficulty": item["difficulty"],
                "senses": senses,
                "examples": examples.get(iid, []),
                "topics": topics.get(iid, []),
                "examTypes": exam_types.get(iid, []),
                "collocationItemIds": collocation_ids,
                "sortOrder": item["sort_order"],
            }
        )

    conn.close()

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    payload = {"version": 1, "items": out}
    OUT_PATH.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    word_count = sum(1 for i in out if i["itemType"] == "word")
    phrase_count = sum(1 for i in out if i["itemType"] == "phrase")
    print(f"导出完成：共 {len(out)} 条（单词 {word_count}，词组 {phrase_count}）")
    print(f"输出：{OUT_PATH}")


if __name__ == "__main__":
    main()
