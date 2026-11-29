"""词汇库扩充（阶段九）相关测试。

覆盖：
1. VocabularyTopic 枚举的 10 个独立主题值（不复用 QuestionTopic）。
2. 标注转换脚本的词头归一化与类型判断。
3. 扩充数据（vocabulary_extension）字段合法性。
"""

from __future__ import annotations

from app.content.vocabulary_extension import VOCABULARY_EXTENSION
from app.content.vocabulary_seed import VOCABULARY_ITEMS
from app.models.practice import ExamType
from app.models.vocabulary import (
    PartOfSpeech,
    PhraseType,
    VocabularyDifficulty,
    VocabularyTopic,
)
from scripts.convert_annotations import (
    HEADWORD_LEMMA,
    _normalize_headword,
    _resolve_topic,
)


def test_vocabulary_topic_has_ten_independent_values() -> None:
    """词汇主题是独立枚举，包含十大主题，且不复用题库 QuestionTopic 的枚举类。"""
    values = {t.value for t in VocabularyTopic}
    assert values == {
        "traditional_culture",
        "traditional_festivals",
        "food_culture",
        "architecture",
        "history",
        "education",
        "science_technology",
        "economy",
        "ecology_environment",
        "social_life",
    }
    # 确认与 QuestionTopic 是不同类
    from app.models.practice import QuestionTopic

    assert VocabularyTopic is not QuestionTopic


def test_headword_lemmatization_normalizes_inflections() -> None:
    """屈折形式归一化为原形，避免复数/过去式成为词头。"""
    assert _normalize_headword("vehicles") == "vehicle"
    assert _normalize_headword("customs") == "custom"
    assert _normalize_headword("faded") == "fade"
    assert _normalize_headword("signifies") == "signify"
    # 派生名词/形容词保留原样
    assert _normalize_headword("auspiciousness") == "auspiciousness"
    assert _normalize_headword("greasiness") == "greasiness"


def test_article_slug_resolves_to_vocabulary_topic() -> None:
    """文章 slug 映射到细分的词汇主题（比文章粗分类更准确）。"""
    assert _resolve_topic("chinese-traditional-festivals") is VocabularyTopic.TRADITIONAL_FESTIVALS
    assert _resolve_topic("textbook-ch07-spring-legend") is VocabularyTopic.TRADITIONAL_FESTIVALS
    assert _resolve_topic("textbook-ch08-tea-basics") is VocabularyTopic.FOOD_CULTURE
    assert _resolve_topic("textbook-overview-national-symbols") is VocabularyTopic.HISTORY
    assert _resolve_topic("textbook-overview-capital-geography") is VocabularyTopic.SOCIAL_LIFE
    assert _resolve_topic("china-high-speed-rail") is VocabularyTopic.SCIENCE_TECHNOLOGY
    assert _resolve_topic("urban-green-space") is VocabularyTopic.ECOLOGY_ENVIRONMENT


def test_extension_data_fields_all_valid() -> None:
    """扩充的原创单词字段全部合法，且均为 word 类型。"""
    valid_topic = {t.value for t in VocabularyTopic}
    valid_exam = {e.value for e in ExamType}
    valid_pos = {p.value for p in PartOfSpeech}
    valid_diff = {d.value for d in VocabularyDifficulty}

    assert len(VOCABULARY_EXTENSION) >= 80
    for i, item in enumerate(VOCABULARY_EXTENSION, 1):
        assert item["type"] == "word", f"{i}: 只能是 word"
        assert item["headword"].strip(), f"{i}: headword"
        assert item["difficulty"] in valid_diff, f"{i}: difficulty"
        assert item["senses"], f"{i}: senses 非空"
        for topic in item["topics"]:
            assert topic in valid_topic, f"{i}: topic {topic}"
        for exam in item["exam_types"]:
            assert exam in valid_exam, f"{i}: exam {exam}"
        for sense in item["senses"]:
            assert sense["meaning"].strip(), f"{i}: meaning 非空"
            assert sense["pos"] in valid_pos, f"{i}: pos {sense['pos']}"
        for ex in item["examples"]:
            assert ex["en"].strip(), f"{i}: 例句 en"
            assert ex["zh"].strip(), f"{i}: 例句 zh"


def test_extension_does_not_collide_with_seed() -> None:
    """扩充单词不与首批 50 词（seed）的词头冲突。"""
    seed_headwords = {
        i["headword"].strip().lower() for i in VOCABULARY_ITEMS if i["type"] == "word"
    }
    ext_headwords = [i["headword"].strip().lower() for i in VOCABULARY_EXTENSION]
    # 本批内无重复
    assert len(ext_headwords) == len(set(ext_headwords)), "扩充词内存在重复"
    # 与 seed 无冲突
    collisions = seed_headwords & set(ext_headwords)
    assert not collisions, f"与首批词冲突：{collisions}"


def test_extension_covers_all_ten_topics() -> None:
    """扩充单词覆盖十大主题。"""
    covered = set()
    for item in VOCABULARY_EXTENSION:
        covered.update(item["topics"])
    assert covered == {t.value for t in VocabularyTopic}
