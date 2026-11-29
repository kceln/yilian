"""add vocabulary topic enum

为词汇库建立独立的 VocabularyTopic 主题枚举，并把 `vocabulary_item_topics.topic`
从「复用题库 QuestionTopic」迁移到「词汇库专属 VocabularyTopic」。

Revision ID: 63886881e732
Revises: 34adb693b003
Create Date: 2026-11-27 21:38:59.752726+08:00

说明
----
`topic` 列在数据库层面始终是 VARCHAR（native_enum=False），本次迁移**不改列类型**，
只做数据值的语义迁移：

- 题库 QuestionTopic 与词汇 VocabularyTopic 是两个独立枚举，语义不同；
- 旧值里「传统文化 / 历史 / 生态」没有独立的 QuestionTopic 值，之前被临时
  映射到 philosophy_religion / world_heritage / economy_society；
- 本次按「单词 headword 语义」精确迁移，把 economy_society 拆分成
  economy / social_life / ecology_environment 三类。

降级时按反向映射恢复旧值（旧值本身是一种有损归类，因此反向映射采用
主题级的一对一兜底，无法精确还原 economy_society 内部的拆分）。
"""
from typing import Sequence, Union

from alembic import op
from sqlalchemy import text

# revision identifiers, used by Alembic.
revision: str = '63886881e732'
down_revision: Union[str, None] = '34adb693b003'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# 旧值（QuestionTopic）→ 新值（VocabularyTopic），主题级一对一映射
TOPIC_UPGRADE_MAP = {
    "philosophy_religion": "traditional_culture",
    "traditional_festivals": "traditional_festivals",
    "food_culture": "food_culture",
    "architecture": "architecture",
    "world_heritage": "history",
    "education": "education",
    "science_technology": "science_technology",
    "tourism_cities": "history",
    "economy_society": None,  # 需按 headword 逐条拆分，见下方 SPECIAL
}

# economy_society 内部的拆分：headword（小写归一化）→ 新主题
# 依据阶段八 seed 数据的原始语义（经济 / 生态 / 社会三组）逐条判定。
ECONOMY_SOCIETY_SPLIT = {
    # —— 经济 economy ——
    "prosperity": "economy",
    "thrive": "economy",
    "contribute to": "economy",
    "flourish": "economy",
    "with the development of": "economy",
    "digital": "economy",
    "innovation": "economy",
    "play a key role in": "economy",
    # —— 生态环境 ecology_environment ——
    "ecology": "ecology_environment",
    "be home to": "ecology_environment",
    "renewable": "ecology_environment",
    "green": "ecology_environment",
    "sustainable": "ecology_environment",
    # —— 社会生活 social_life ——
    "harmony": "social_life",
    "well-being": "social_life",
    "diverse": "social_life",
    "livelihood": "social_life",
    "urbanization": "social_life",
    "be rich in": "economy",
}

# 降级反向映射（新主题 → 旧 QuestionTopic 值）
TOPIC_DOWNGRADE_MAP = {
    "traditional_culture": "philosophy_religion",
    "traditional_festivals": "traditional_festivals",
    "food_culture": "food_culture",
    "architecture": "architecture",
    "history": "world_heritage",
    "education": "education",
    "science_technology": "science_technology",
    "economy": "economy_society",
    "ecology_environment": "economy_society",
    "social_life": "economy_society",
}


def _headword_for_item_id(conn, item_id: int) -> str:
    """取条目的 headword 归一化形式（词或词组）。"""
    row = conn.execute(
        text("SELECT headword FROM translation_vocabularies WHERE id = :id"),
        {"id": item_id},
    ).fetchone()
    if row is not None:
        return (row[0] or "").strip().lower()
    row = conn.execute(
        text("SELECT text FROM translation_phrases WHERE id = :id"),
        {"id": item_id},
    ).fetchone()
    if row is not None:
        return " ".join((row[0] or "").strip().lower().split())
    return ""


def upgrade() -> None:
    conn = op.get_bind()

    # 1) 主题级一对一映射（economy_society 之外的值）
    for old, new in TOPIC_UPGRADE_MAP.items():
        if new is None:
            continue
        conn.execute(
            text("UPDATE vocabulary_item_topics SET topic = :new WHERE topic = :old"),
            {"new": new, "old": old},
        )

    # 2) economy_society 按 headword 精确拆分
    rows = conn.execute(
        text("SELECT item_id, topic FROM vocabulary_item_topics WHERE topic = 'economy_society'")
    ).fetchall()
    for item_id, _topic in rows:
        headword = _headword_for_item_id(conn, item_id)
        new_topic = ECONOMY_SOCIETY_SPLIT.get(headword, "social_life")
        conn.execute(
            text(
                "UPDATE vocabulary_item_topics SET topic = :new "
                "WHERE item_id = :id AND topic = 'economy_society'"
            ),
            {"new": new_topic, "id": item_id},
        )


def downgrade() -> None:
    conn = op.get_bind()
    for new, old in TOPIC_DOWNGRADE_MAP.items():
        conn.execute(
            text("UPDATE vocabulary_item_topics SET topic = :old WHERE topic = :new"),
            {"old": old, "new": new},
        )
