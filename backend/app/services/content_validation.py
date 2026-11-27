"""重点标注的字符位置校验。

坐标约定（前后端必须一致）
--------------------------
1. 所有 start / end 都是 **Unicode 码点（code point）偏移**，等价于 Python ``str`` 下标，
   区间为左闭右开 ``[start, end)``，即 ``text[start:end]`` 就是标注内容。
2. JavaScript 的 ``String`` 下标是 UTF-16 码元，两者在 BMP（U+0000–U+FFFF）范围内
   完全一致，只有增补平面字符（emoji、CJK 扩展 B 区生僻字等）才会错位。
   因此写入时额外要求文本 **不得包含 BMP 以外字符**，从源头保证两端偏移等价，
   前端可以直接用 ``text.slice(start, end)`` 而不会切错。
3. 同一句子、同一种语言内的标注区间不允许重叠，避免渲染时互相覆盖。

这些规则在数据写入（``before_flush``）阶段强制校验，不合规直接抛出明确错误，
而不是等到前端展示异常才暴露。
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass

BMP_MAX = 0xFFFF


class ContentValidationError(ValueError):
    """内容数据不合规。调用方应把它转换成明确的业务错误提示。"""


@dataclass(frozen=True)
class Span:
    """一段文本区间。"""

    start: int
    end: int
    label: str = ""

    def overlaps(self, other: Span) -> bool:
        return self.start < other.end and other.start < self.end


def ensure_bmp(field_name: str, text: str) -> None:
    """拒绝 BMP 以外的字符，保证 Python / JavaScript 偏移语义等价。"""
    for offset, char in enumerate(text):
        if ord(char) > BMP_MAX:
            raise ContentValidationError(
                f"{field_name} 第 {offset} 个字符 U+{ord(char):04X} 位于 BMP 之外，"
                "会导致前端（UTF-16）与本服务（码点）偏移不一致，请替换为标准汉字或删除该字符"
            )


def validate_span(
    *,
    field_name: str,
    source: str,
    start: int,
    end: int,
    declared_text: str,
) -> None:
    """校验单个语言的标注区间。"""
    text_len = len(source)

    if not isinstance(start, int) or not isinstance(end, int):
        raise ContentValidationError(f"{field_name} 的起止位置必须是整数")

    if start < 0 or end < 0:
        raise ContentValidationError(
            f"{field_name} 的起止位置不能为负数（start={start}, end={end}）"
        )

    if start >= end:
        raise ContentValidationError(
            f"{field_name} 的起始位置必须小于结束位置（start={start}, end={end}）"
        )

    if end > text_len:
        raise ContentValidationError(
            f"{field_name} 的结束位置 {end} 超出文本长度 {text_len}"
        )

    actual = source[start:end]
    if actual != declared_text:
        raise ContentValidationError(
            f"{field_name} 保存的内容「{declared_text}」与区间 "
            f"[{start}, {end}) 实际切片「{actual}」不一致"
        )


def find_overlaps(spans: Sequence[Span]) -> list[tuple[Span, Span]]:
    """返回互相重叠的区间对（已按起点排序，线性扫描）。"""
    ordered = sorted(spans, key=lambda item: (item.start, item.end))
    overlaps: list[tuple[Span, Span]] = []
    for previous, current in zip(ordered, ordered[1:], strict=False):
        if current.overlaps(previous):
            overlaps.append((previous, current))
    return overlaps


def validate_annotation_fields(
    *,
    label: str,
    english_source: str,
    chinese_source: str,
    english_start: int,
    english_end: int,
    english_text: str,
    chinese_start: int,
    chinese_end: int,
    chinese_text: str,
) -> None:
    """校验一条标注在中英两侧的位置是否合法。

    ``label`` 只用于拼错误信息，方便定位到具体句子。
    """
    ensure_bmp(f"{label} 英文原文", english_source)
    ensure_bmp(f"{label} 中文原文", chinese_source)

    validate_span(
        field_name=f"{label} 英文标注",
        source=english_source,
        start=english_start,
        end=english_end,
        declared_text=english_text,
    )
    validate_span(
        field_name=f"{label} 中文标注",
        source=chinese_source,
        start=chinese_start,
        end=chinese_end,
        declared_text=chinese_text,
    )


def validate_span_uniqueness(label: str, spans: Iterable[Span]) -> None:
    """同一语言内不允许标注区间重叠。"""
    overlaps = find_overlaps(list(spans))
    if not overlaps:
        return
    detail = "；".join(
        f"「{left.label}」[{left.start},{left.end}) 与 「{right.label}」"
        f"[{right.start},{right.end}) 重叠"
        for left, right in overlaps
    )
    raise ContentValidationError(f"{label} 存在重叠标注：{detail}")
