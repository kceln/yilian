"""重点标注写入校验测试。

这些用例直接操作会话，验证「数据写入时就报错」，
而不是等前端渲染异常才发现位置不对。
"""

from __future__ import annotations

from uuid import uuid4

import pytest
from sqlalchemy.orm import Session

from app.models.article import (
    AnnotationType,
    Article,
    ArticleAnnotation,
    ArticleCategory,
    ArticleLevel,
    ArticleSentence,
    ArticleStatus,
    ContentSourceType,
)
from app.services.content_validation import (
    ContentValidationError,
    Span,
    find_overlaps,
    validate_span,
)

EN = "Traditional Chinese festivals form an important part of Chinese culture."
ZH = "中国传统节日是中华文化的重要组成部分。"


def _make_sentence(session: Session, english: str = EN, chinese: str = ZH) -> ArticleSentence:
    article = Article(
        slug=f"tmp-{uuid4().hex[:10]}",
        title="校验用临时文章",
        summary="仅用于单元测试",
        category=ArticleCategory.TRADITIONAL_CULTURE,
        level=ArticleLevel.CET4_BASIC,
        estimated_minutes=1,
        source_type=ContentSourceType.ORIGINAL,
        source_label="平台原创练习素材，非历年真题",
        status=ArticleStatus.DRAFT,
    )
    sentence = ArticleSentence(
        paragraph_index=0,
        sentence_index=0,
        chinese_text=chinese,
        english_text=english,
        sort_order=0,
    )
    article.sentences.append(sentence)
    session.add(article)
    session.flush()
    return sentence


def _annotation(
    *,
    en: tuple[int, int],
    zh: tuple[int, int],
    en_text: str,
    zh_text: str,
    sort_order: int = 0,
) -> ArticleAnnotation:
    return ArticleAnnotation(
        annotation_type=AnnotationType.VOCABULARY,
        english_start=en[0],
        english_end=en[1],
        chinese_start=zh[0],
        chinese_end=zh[1],
        english_text=en_text,
        chinese_text=zh_text,
        meaning="测试释义",
        sort_order=sort_order,
    )


def test_valid_annotation_can_be_saved(session: Session) -> None:
    sentence = _make_sentence(session)
    sentence.annotations.append(
        _annotation(en=(0, 11), zh=(0, 6), en_text="Traditional", zh_text="中国传统节日")
    )
    session.flush()  # 不抛异常即通过


def test_slice_mismatch_is_rejected(session: Session) -> None:
    sentence = _make_sentence(session)
    # 声明内容是 Traditional，但 [0, 5) 实际切出的是 Tradi
    sentence.annotations.append(
        _annotation(en=(0, 5), zh=(0, 6), en_text="Traditional", zh_text="中国传统节日")
    )
    with pytest.raises(ContentValidationError, match="不一致"):
        session.flush()


def test_chinese_slice_mismatch_is_rejected(session: Session) -> None:
    sentence = _make_sentence(session)
    sentence.annotations.append(
        _annotation(en=(0, 11), zh=(0, 4), en_text="Traditional", zh_text="中国传统节日")
    )
    with pytest.raises(ContentValidationError, match="不一致"):
        session.flush()


def test_end_beyond_text_length_is_rejected(session: Session) -> None:
    sentence = _make_sentence(session)
    sentence.annotations.append(
        _annotation(
            en=(0, len(EN) + 10),
            zh=(0, 4),
            en_text=EN + "x" * 10,
            zh_text="中国传统",
        )
    )
    with pytest.raises(ContentValidationError, match="超出文本长度"):
        session.flush()


def test_start_must_be_less_than_end(session: Session) -> None:
    sentence = _make_sentence(session)
    sentence.annotations.append(
        _annotation(en=(5, 5), zh=(0, 4), en_text="", zh_text="中国传统")
    )
    with pytest.raises(ContentValidationError, match="小于结束位置"):
        session.flush()


def test_negative_offset_is_rejected(session: Session) -> None:
    sentence = _make_sentence(session)
    sentence.annotations.append(
        _annotation(en=(-2, 11), zh=(0, 4), en_text="Traditional", zh_text="中国传统")
    )
    with pytest.raises(ContentValidationError, match="不能为负数"):
        session.flush()


def test_overlapping_annotations_are_rejected(session: Session) -> None:
    sentence = _make_sentence(session)
    # 两条标注各自切片合法，但英文 [0,11) 与 [0,19)、中文 [0,6) 与 [0,4) 互相重叠
    sentence.annotations.append(
        _annotation(en=(0, 11), zh=(0, 6), en_text="Traditional", zh_text="中国传统节日")
    )
    sentence.annotations.append(
        _annotation(
            en=(0, 19),
            zh=(0, 4),
            en_text="Traditional Chinese",
            zh_text="中国传统",
            sort_order=1,
        )
    )
    with pytest.raises(ContentValidationError, match="重叠"):
        session.flush()


def test_adjacent_annotations_are_allowed(session: Session) -> None:
    sentence = _make_sentence(session)
    sentence.annotations.append(
        _annotation(en=(0, 11), zh=(0, 6), en_text="Traditional", zh_text="中国传统节日")
    )
    # [12, 19) 与 [0, 11) 相邻但不重叠
    sentence.annotations.append(
        _annotation(
            en=(12, 19), zh=(6, 8), en_text="Chinese", zh_text="是中", sort_order=1
        )
    )
    session.flush()


def test_non_bmp_character_is_rejected(session: Session) -> None:
    """BMP 以外字符会让 Python 码点与 JS UTF-16 偏移错位，必须拒绝。"""
    english = "A rare character 𠮷 appears here."
    chinese = "这里出现了一个生僻字𠮷。"
    sentence = _make_sentence(session, english=english, chinese=chinese)
    sentence.annotations.append(
        _annotation(en=(0, 6), zh=(0, 6), en_text=english[0:6], zh_text=chinese[0:6])
    )
    with pytest.raises(ContentValidationError, match="BMP"):
        session.flush()


def test_validate_span_helper_directly() -> None:
    validate_span(field_name="测试", source="abcdef", start=1, end=3, declared_text="bc")
    with pytest.raises(ContentValidationError):
        validate_span(field_name="测试", source="abcdef", start=1, end=3, declared_text="bd")


def test_find_overlaps_helper() -> None:
    spans = [Span(0, 5, "A"), Span(4, 8, "B"), Span(10, 12, "C")]
    assert [(left.label, right.label) for left, right in find_overlaps(spans)] == [
        ("A", "B")
    ]
